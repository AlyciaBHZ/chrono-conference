"""同步登记章节里的公开统计区块；历史快照、数学解释与视频脚本由作者维护。"""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import difflib
import json
from pathlib import Path
import re
import statistics
import subprocess
import sys
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / ".chrono-harness/research-sync.json"


def stamp(value):
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_time(value):
    if not isinstance(value, str) or not re.fullmatch(
            r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|\+00:00)", value):
        raise ValueError(f"expected UTC timestamp: {value!r}")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() != timedelta(0):
        raise ValueError(f"expected UTC timestamp: {value}")
    return result


def display_time(value, lang):
    at = parse_time(value)
    if lang == "zh":
        return f"{at.year} 年 {at.month} 月 {at.day} 日 {at:%H:%M} UTC"
    return f"{at:%B} {at.day}, {at.year} at {at:%H:%M} UTC"


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def command_error(exc):
    return (getattr(exc, "stderr", None) or str(exc)).strip()


def command_json(argv, payload=None):
    run = subprocess.run(argv, input=json.dumps(payload) if payload else None,
                         text=True, capture_output=True, timeout=120, check=True)
    try:
        data = json.loads(run.stdout, object_pairs_hook=unique_object)
    except ValueError as exc:
        raise ValueError(f"invalid JSON from {argv[-1]}: {exc}") from exc
    if isinstance(data, dict) and data.get("errors"):
        raise ValueError(f"source reported errors: {data['errors']}")
    return data


def public_json(url, *, max_time=45):
    return command_json(["curl", "--fail", "--silent", "--show-error", "--location",
                         "--max-time", str(max_time), url])


def github(endpoint):
    return command_json(["gh", "api", endpoint])


def integer(value):
    if type(value) is not int or value < 0:
        raise ValueError(f"expected nonnegative integer, got {value!r}")
    return value


def require_schema(data, key, expected):
    if object_value(data, key).get(key) != expected:
        raise ValueError(f"expected {expected}, got {data.get(key)!r}")


def object_value(data, field):
    if not isinstance(data, dict):
        raise ValueError(f"{field} must be an object")
    return data


def array_value(data, field):
    if not isinstance(data, list):
        raise ValueError(f"{field} must be an array")
    return data


def full_sha(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{40}", value):
        raise ValueError(f"expected a full Git SHA, got {value!r}")
    return value


def collect_live(sources):
    inventory = public_json(sources["live_inventory"])
    require_schema(inventory, "schema", "trureturing-live.v1")
    at = inventory["collected_at"]
    parse_time(at)
    repositories = array_value(inventory["repositories"], "Live repositories")
    available = [object_value(repo, "Live repository").get("available") for repo in repositories]
    if any(type(flag) is not bool for flag in available):
        raise ValueError("Live repository available must be a boolean")

    result = dict(at=at, repositories=sum(available))
    try:
        stream = public_json(sources["live_stream"], max_time=10)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        # The public directory has its own timestamp and repository scope.
        print(f"Live stream unavailable, using the public directory ({command_error(exc)})", file=sys.stderr)
        return dict(result, stream_status="unavailable")
    require_schema(stream, "schema", "trureturing-live-stream.v1")
    organization = object_value(stream["organization"], "Live stream organization")
    departments = array_value(organization["departments"], "Live stream departments")
    for department in departments:
        object_value(department, "Live stream department")
    parse_time(stream["observed_at"])
    return dict(result, stream_status="available", departments=len(departments),
                stream_at=stream["observed_at"])


def collect_lean4human(url):
    overview = object_value(public_json(url), "Lean4Human overview")
    parse_time(overview["updatedAt"])
    fields = ("totalProblems", "unprovedProblems", "provedProblems",
              "disprovedProblems", "inscribedDiscoverers")
    counts = {field: integer(overview[field]) for field in fields}
    if counts["totalProblems"] != sum(counts[field] for field in fields[1:4]):
        raise ValueError("Lean4Human status counts do not match totalProblems")
    return dict(updatedAt=overview["updatedAt"], **counts)


def public_repository(repo):
    metadata = object_value(github(f"repos/{repo}"), "GitHub repository")
    if str(metadata.get("full_name")).casefold() != repo.casefold():
        raise ValueError(f"GitHub returned different repository metadata for {repo}")
    if metadata.get("private") is not False or metadata.get("visibility", "public") != "public":
        raise ValueError(f"{repo}: expected a public repository")
    branch = metadata.get("default_branch")
    if not isinstance(branch, str) or not branch:
        raise ValueError(f"{repo}: expected a default branch")
    return branch


def commit_sha(repo, ref):
    return full_sha(github(f"repos/{repo}/commits/{quote(ref, safe='')}")["sha"])


def collect_monographs(repositories):
    result = []
    for repo in repositories:
        commit = commit_sha(repo, public_repository(repo))
        url = f"https://raw.githubusercontent.com/{repo}/{commit}/trureturing.lock.json"
        lock = public_json(url)
        require_schema(lock, "schema", "trureturing-books.lock.v1")
        if "commit" not in lock or lock.get("mode", "frozen-state") != "frozen-state":
            raise ValueError(f"{repo}@{commit}: expected a pinned frozen-state Lean lock")
        upstream = lock["repo"]
        if not isinstance(upstream, str) or not re.fullmatch(r"[\w.-]+/[\w.-]+", upstream, re.ASCII):
            raise ValueError(f"{repo}@{commit}: invalid Lean source repository")
        lean_commit = full_sha(lock["commit"])
        declarations = object_value(lock["declarations"], f"{repo} lock declarations")
        theorems = 0
        for gid, declaration in declarations.items():
            kind = object_value(declaration, f"{repo} declaration {gid}").get("kind")
            if not gid or not isinstance(kind, str) or not re.fullmatch(r"[A-Za-z_]+", kind):
                raise ValueError(f"{repo} declaration {gid!r}: invalid declaration kind")
            theorems += kind == "theorem"
        result.append(dict(repo=repo, commit=commit, lean_repo=upstream, lean_commit=lean_commit,
                           declarations=len(declarations), theorems=theorems))
    return result


def release_commit(repo, tag):
    ref = github(f"repos/{repo}/git/ref/tags/{quote(tag, safe='')}")
    if ref.get("ref") != f"refs/tags/{tag}":
        raise ValueError(f"{repo}: release tag ref does not match {tag}")
    target = ref["object"]
    seen = set()
    for _ in range(8):
        sha = full_sha(target["sha"])
        if target["type"] == "commit":
            return sha
        if target["type"] != "tag" or sha in seen:
            break
        seen.add(sha)
        annotated = github(f"repos/{repo}/git/tags/{sha}")
        if annotated.get("sha") != sha:
            raise ValueError(f"{repo}: annotated tag response does not match {sha}")
        target = annotated["object"]
    raise ValueError(f"{repo}: release tag {tag} does not resolve to a commit")


def collect_release(repo):
    branch = public_repository(repo)
    try:
        release = github(f"repos/{repo}/releases/latest")
    except subprocess.CalledProcessError as exc:
        if not (exc.stderr or "").strip().endswith("(HTTP 404)"):
            raise
        return dict(repo=repo, tag=None, commit=commit_sha(repo, branch))

    tag = release.get("tag_name")
    if (release.get("draft") is not False or release.get("prerelease") is not False
            or not isinstance(tag, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,127}", tag)):
        raise ValueError(f"{repo}: expected a public stable release with a valid tag")
    return dict(repo=repo, tag=tag, commit=release_commit(repo, tag))


def collect_ecosystem(organizations, repositories):
    counts = {}
    for org in organizations:
        metadata = object_value(github(f"orgs/{org}"), "GitHub organization")
        if str(metadata.get("login")).casefold() != org.casefold():
            raise ValueError(f"GitHub returned different organization metadata for {org}")
        counts[org] = integer(metadata["public_repos"])
    return dict(organizations=counts, releases=[collect_release(repo) for repo in repositories])


def activity(sources, end):
    """固定 dev SHA，按完整 UTC 小时分别查询可达提交数量，不使用浅克隆或 Live 样本。"""
    start = parse_time(sources["activity_start"])
    if start.minute or start.second or start.microsecond or end <= start:
        raise ValueError("activity requires an hourly UTC start before the cutoff")
    repo, branch = sources["activity_repository"], sources["activity_branch"]
    sha = commit_sha(repo, branch)
    owner, name = repo.split("/")
    counts = []
    slots = int((end - start).total_seconds() / 3600)
    for first in range(0, slots, 24):
        fields = []
        for slot in range(first, min(first + 24, slots)):
            lo = start + timedelta(hours=slot)
            hi = lo + timedelta(hours=1) - timedelta(seconds=1)
            fields.append(f'h{slot}: history(since:"{stamp(lo)}",until:"{stamp(hi)}",first:1) {{ totalCount }}')
        query = (f'query {{ repository(owner:{json.dumps(owner)},name:{json.dumps(name)}) {{ '
                 f'object(oid:{json.dumps(sha)}) {{ ... on Commit {{ {" ".join(fields)} }} }} }} }}')
        data = command_json(["gh", "api", "graphql", "--input", "-"], {"query": query})
        rows = data["data"]["repository"]["object"]
        counts.extend(integer(rows[f"h{slot}"]["totalCount"])
                      for slot in range(first, min(first + 24, slots)))
    until = stamp(end - timedelta(seconds=1))
    query = (f'query {{ repository(owner:{json.dumps(owner)},name:{json.dumps(name)}) {{ '
             f'object(oid:{json.dumps(sha)}) {{ ... on Commit {{ '
             f'history(since:"{stamp(start)}",until:"{until}",first:1) {{ totalCount }} }} }} }} }}')
    total = command_json(["gh", "api", "graphql", "--input", "-"], {"query": query})
    if integer(total["data"]["repository"]["object"]["history"]["totalCount"]) != sum(counts):
        raise ValueError("hourly commit counts do not match the full-window total")
    search = f"repo:{repo} is:pr is:merged base:{branch} merged:{stamp(start)}..{until}"
    prs = github(f"search/issues?q={quote(search, safe='')}&per_page=1")
    if prs.get("incomplete_results") is not False:
        raise ValueError("GitHub PR search is incomplete")
    merged = integer(prs["total_count"])
    return dict(start=stamp(start), end=stamp(end), sha=sha, hours=slots,
                active_hours=sum(n > 0 for n in counts), commits=sum(counts),
                median=statistics.median(counts), merged_prs=merged,
                prs_per_day=round(merged * 24 / slots))


def collect(config, end):
    s = config["sources"]
    live = collect_live(s)
    catalog = public_json(s["pages_catalog"])
    ranking = public_json(s["pages_ranking"])
    publications = public_json(s["pages_publications"])
    for data, key, schema in ((catalog, "schema_version", "pages-research-catalog.v1"),
                              (ranking, "schema_version", "contribution-ranking.v4"),
                              (publications, "schema_version", "publication-index.v1")):
        require_schema(data, key, schema)
    pages_sha = full_sha(catalog["source_commit"])
    if pages_sha != ranking["source_commit"]:
        raise ValueError("Pages catalogue and ranking come from different source commits")
    families = catalog["families"]
    ids = {r["id"] for r in families}
    if len(ids) != len(families) or ids != {r["id"] for r in ranking["results"]}:
        raise ValueError("Pages catalogue and ranking IDs do not agree")
    kinds = Counter(r["kind"] for r in families)
    if set(kinds) - {"proved", "refuted"}:
        raise ValueError(f"unsupported Pages result kinds: {kinds}")
    math_repo = s["mathesis_repository"]
    math_sha = commit_sha(math_repo, s["mathesis_ref"])
    base = f"https://raw.githubusercontent.com/{math_repo}/{math_sha}"
    math = public_json(base + "/stats.json")
    snapshot = public_json(base + "/snapshot.json")
    parse_time(math["snapshot_time"])
    if math["snapshot_time"] != snapshot["time"]:
        raise ValueError("Mathesis stats and snapshot times do not agree")
    for key in ("public_papers", "papers_with_doi", "papers_with_lean_source", "registered_statements"):
        integer(math[key])
    if max(math["papers_with_doi"], math["papers_with_lean_source"]) > math["public_papers"]:
        raise ValueError("Mathesis paper subsets exceed the public-paper count")
    parse_time(publications["updated_at"])
    notes = publications["notes"]
    if len({n["id"] for n in notes}) != len(notes):
        raise ValueError("duplicate publication note IDs")
    approved = "https://mathesis-omega-research.apps.chrono-ai.fun/papers/"
    if any(not n["mathesis_url"].startswith(approved) or "version=" not in n["mathesis_url"] for n in notes):
        raise ValueError("publication notes require exact Mathesis version links")
    return dict(live=live,
                lean4human=collect_lean4human(s["lean4human"]),
                monographs=dict(books=collect_monographs(s["monograph_repositories"])),
                ecosystem=collect_ecosystem(s["ecosystem_organizations"], s["ecosystem_repositories"]),
                pages=dict(sha=pages_sha, total=len(families), proved=kinds["proved"], refuted=kinds["refuted"],
                           top_ids=[r["id"] for r in ranking["results"][:3]]),
                mathesis=dict(math, sha=math_sha),
                publications=dict(at=publications["updated_at"], notes=len(notes),
                                  problems=len({p for n in notes for p in n["problem_ids"]})),
                activity=activity(s, end),
                observed_at=stamp(datetime.now(timezone.utc)))


def render_live(live, lang):
    at = display_time(live["at"], lang)
    count = live["repositories"]
    if lang == "zh":
        summary = f'截至 **{at}**，Live 公共目录中可访问的仓库为 **{count:,} 个**。'
        if live["stream_status"] == "unavailable":
            return summary + " 本次采集未取得发布流的部门数据。"
        stream_at = display_time(live["stream_at"], lang)
        return summary + f' **{stream_at}** 的发布流列出 **{live["departments"]:,} 个部门**。'
    summary = f'As of **{at}**, the Live public inventory lists **{count:,} accessible repositories**.'
    if live["stream_status"] == "unavailable":
        return summary + " Department data was unavailable for this refresh."
    stream_at = display_time(live["stream_at"], lang)
    return summary + f' The publication stream at **{stream_at}** lists **{live["departments"]:,} departments**.'


def render_lean4human(overview, lang):
    at = display_time(overview["updatedAt"], lang)
    total, open_count, proved, disproved, discoverers = (
        overview[field] for field in ("totalProblems", "unprovedProblems", "provedProblems",
                                      "disprovedProblems", "inscribedDiscoverers"))
    if lang == "zh":
        return (f"Lean4Human 在 **{at}** 更新的公开总览收录 **{total:,} 个问题**，其中 "
                f"**{open_count:,} 个待证明**、**{proved:,} 个已证明**、**{disproved:,} 个已反驳**。"
                f"平台登记了 **{discoverers:,} 位入铭发现者**。")
    return (f"Lean4Human's public overview, updated at **{at}**, records **{total:,} problems**, "
            f"with **{open_count:,} unproved**, **{proved:,} proved**, and **{disproved:,} disproved**. "
            f"The platform lists **{discoverers:,} inscribed discoverers**.")


def render_monographs(books, observed_at, lang):
    at = display_time(observed_at, lang)
    if lang == "zh":
        intro = (f"下表记录 **{at}** 读取的专著仓库修订和各自锁定的 Lean 修订。"
                 "声明数按锁文件中的唯一标识统计，定理数是其中的定理条目数。")
        header = "| 专著仓库 | 书稿提交 | Lean 源仓与锁定提交 | 冻结声明 | 其中定理 |"
    else:
        intro = (f"The table records the monograph revisions and their Lean pins retrieved at **{at}**. "
                 "The declaration count uses unique lockfile identifiers and includes the theorem entries.")
        header = "| Monograph repository | Book commit | Pinned Lean repository and commit | Frozen declarations | Theorems |"
    rows = [intro, "", header, "| --- | --- | --- | ---: | ---: |"]
    for book in books:
        rows.append(f'| `{book["repo"]}` | `{book["commit"]}` | '
                    f'`{book["lean_repo"]}@{book["lean_commit"]}` | {book["declarations"]:,} | {book["theorems"]:,} |')
    return "\n".join(rows)


def render_ecosystem(ecosystem, observed_at, lang):
    at = display_time(observed_at, lang)
    counts = ecosystem["organizations"]
    total = sum(counts.values())
    if lang == "zh":
        intro = f"截至 **{at}**，GitHub 报告下列组织共有 **{total:,} 个公开仓库**。"
        counts_header = "| GitHub 组织 | 公开仓库数 |"
        releases_header = "| 核心仓库 | 最新公开稳定版标签 | 提交 |"
        missing = "无稳定版，列出默认分支提交"
    else:
        intro = f"As of **{at}**, GitHub reports **{total:,} public repositories** across the organizations below."
        counts_header = "| GitHub organization | Public repositories |"
        releases_header = "| Core repository | Latest public stable release tag | Commit |"
        missing = "No stable release, default-branch commit shown"
    rows = [intro, "", counts_header, "| --- | ---: |"]
    rows.extend(f"| `{org}` | {count:,} |" for org, count in counts.items())
    rows.extend(["", releases_header, "| --- | --- | --- |"])
    for release in ecosystem["releases"]:
        tag = f'`{release["tag"]}`' if release["tag"] else missing
        rows.append(f'| `{release["repo"]}` | {tag} | `{release["commit"]}` |')
    return "\n".join(rows)


def render(data, lang):
    a, p, m, n = (data[k] for k in ("activity", "pages", "mathesis", "publications"))
    observed_at = data["observed_at"]
    shared = {
        "live": render_live(data["live"], lang),
        "lean4human": render_lean4human(data["lean4human"], lang),
        "monographs": render_monographs(data["monographs"]["books"], observed_at, lang),
        "ecosystem": render_ecosystem(data["ecosystem"], observed_at, lang),
    }
    days, hours = divmod(a["hours"], 24)
    pct = a["active_hours"] * 100 / a["hours"]
    activity_start, activity_end, math_at = (
        display_time(v, lang) for v in (a["start"], a["end"], m["snapshot_time"]))
    if lang == "zh":
        return {
            **shared,
            "activity": f'**持续运行的研究记录。** 从 **{activity_start}** 起，到 **{activity_end}**，这条研究记录已延续 **{days} 天 {hours} 小时**，其中 **{a["active_hours"]:,} / {a["hours"]:,} 个完整 UTC 小时有提交记录（{pct:.1f}%）**。按 `the-omega-institute/trureturing` 的 `dev` 主线快照 `{a["sha"][:8]}`，以 UTC 提交时间统计，同期累计 **{a["commits"]:,} 次提交**，每小时提交数中位数为 **{a["median"]:g} 次**；GitHub 记录 **{a["merged_prs"]:,} 个 PR 合入 `dev`**，日均约 **{a["prs_per_day"]:,} 个**。',
            "pages": f'Pages 的公开成果目录在源提交 `{p["sha"][:8]}` 的发布快照中展示了 **{p["total"]:,} 项数学题解**，其中 **{p["proved"]:,} 项证明**、**{p["refuted"]:,} 项反驳**。每项结果对应一个问题及其精确陈述和证明材料。',
            "mathesis": f'Mathesis 的 **{math_at}** 目录快照收录 **{m["public_papers"]:,} 篇公开论文**，其中 **{m["papers_with_doi"]:,} 篇有 DOI、{m["papers_with_lean_source"]:,} 篇关联 Lean 源码**，登记 **{m["registered_statements"]:,} 条结构化数学陈述**。读者可以从论文定位到具体命题、源文和证明材料。',
            "publications": f'公开出版索引已把 **{n["notes"]:,} 份研究短文**关联到 **{n["problems"]:,} 个不同的研究问题**，每份短文都链接到 Mathesis 的确切版本。一个新读者可以从论文进入问题，从问题找到证据，再把它用到自己的研究中。'
        }
    return {
        **shared,
        "activity": f'**Continuous research activity.** From **{activity_start}** through **{activity_end}**, the record spans **{days} days and {hours} hours**, with commits in **{a["active_hours"]:,} / {a["hours"]:,} complete UTC hours ({pct:.1f}%)**. The `dev` history of `the-omega-institute/trureturing` at snapshot `{a["sha"][:8]}`, grouped by UTC committer timestamp, recorded **{a["commits"]:,} commits** over that period, with a median of **{a["median"]:g} commits per hour**. GitHub recorded **{a["merged_prs"]:,} PRs merged into `dev`** during the same period, averaging approximately **{a["prs_per_day"]:,} per day**.',
        "pages": f'The public Pages catalogue displays **{p["total"]:,} mathematical problem resolutions** in its release snapshot from source commit `{p["sha"][:8]}`, including **{p["proved"]:,} proofs** and **{p["refuted"]:,} refutations**. Each result retains its question, exact statement and proof materials.',
        "mathesis": f'The Mathesis catalogue snapshot at **{math_at}** contains **{m["public_papers"]:,} public papers**, including **{m["papers_with_doi"]:,} with DOIs** and **{m["papers_with_lean_source"]:,} linked to Lean source**, with **{m["registered_statements"]:,} registered mathematical statements**. Readers can trace a paper to individual claims, its source text and supporting materials.',
        "publications": f'The public publication index connects **{n["notes"]:,} research notes** to **{n["problems"]:,} distinct research questions**, with every note linking to an exact Mathesis version. A reader can move from a paper to its question, inspect the evidence and use the result in further research.'
    }


def replace_block(text, key, body):
    begin, end = f"<!-- research-sync:{key}:begin -->", f"<!-- research-sync:{key}:end -->"
    if text.count(begin) != 1 or text.count(end) != 1 or text.index(begin) > text.index(end):
        raise ValueError(f"expected exactly one {key} block")
    before, rest = text.split(begin)
    old, after = rest.split(end)
    if re.search(r"<!-- research-sync:[a-z0-9-]+:(?:begin|end) -->", old):
        raise ValueError(f"nested research-sync marker in {key} block")
    return before + begin + "\n" + body + "\n" + end + after


def update(config, data, root=ROOT, write=False):
    # 先准备两种语言的全部变更；来源失败或缺标记时不覆盖任何正文。
    # 每个目标章节只写它登记的区块；同一区块在各卷使用同一段统计文字。
    changes = {}
    for lang in ("zh", "en"):
        rendered = render(data, lang)
        for target in config["targets"]:
            path = root / target["book"] / lang / target["chapter"]
            before = text = path.read_bytes().decode("utf-8")
            for key in target["blocks"]:
                fields = ("sha", "at", "stream_at", "stream_status",
                          "snapshot_time", "start", "end", "updatedAt")
                evidence = {"observed_at": data["observed_at"],
                            **{field: data[key][field] for field in fields if field in data[key]}}
                text = replace_block(text, key, rendered[key] + "\n<!-- research-sync:evidence " + json.dumps(evidence) + " -->")
            if text != before:
                changes[path] = text
    if write:
        for path, text in changes.items():
            path.write_bytes(text.encode("utf-8"))
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="写入指定统计区块")
    mode.add_argument("--dry-run", action="store_true", help="预览统计数据与正文改动")
    args = parser.parse_args()
    config = json.loads(CONFIG.read_text())
    cutoff = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    data = collect(config, cutoff)
    changes = update(config, data, write=args.write)
    if args.dry_run:
        for path, contents in changes.items():
            relative = path.relative_to(ROOT)
            before = path.read_text(encoding="utf-8")
            sys.stderr.writelines(difflib.unified_diff(
                before.splitlines(keepends=True), contents.splitlines(keepends=True),
                fromfile=f"a/{relative}", tofile=f"b/{relative}",
            ))
    print(json.dumps(data, ensure_ascii=False, indent=2))
    print(f"{'updated' if args.write else 'would update'} {len(changes)} chapter files", file=sys.stderr)
    if data["pages"]["top_ids"] != config["selected_examples"]:
        print("Pages 排序前三项已变化；请人工复核例子，现有数学解释保持原文。", file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, TypeError, AttributeError, OSError, subprocess.SubprocessError) as exc:
        print(f"research-sync failed: {command_error(exc)}", file=sys.stderr)
        raise SystemExit(1)
