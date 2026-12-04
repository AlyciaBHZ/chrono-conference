"""同步登记章节里的公开统计区块；历史快照、数学解释与视频脚本由作者维护。"""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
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
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() != timedelta(0):
        raise ValueError(f"expected UTC timestamp: {value}")
    return result


def display_time(value, lang):
    at = parse_time(value)
    if lang == "zh":
        return f"{at.year} 年 {at.month} 月 {at.day} 日 {at:%H:%M} UTC"
    return f"{at:%B} {at.day}, {at.year} at {at:%H:%M} UTC"


def command_json(argv, payload=None):
    run = subprocess.run(argv, input=json.dumps(payload) if payload else None,
                         text=True, capture_output=True, timeout=120, check=True)
    data = json.loads(run.stdout)
    if isinstance(data, dict) and data.get("errors"):
        raise ValueError(f"source reported errors: {data['errors']}")
    return data


def public_json(url):
    return command_json(["curl", "--fail", "--silent", "--show-error", "--location",
                         "--max-time", "45", url])


def github(endpoint):
    return command_json(["gh", "api", endpoint])


def integer(value):
    if type(value) is not int or value < 0:
        raise ValueError(f"expected nonnegative integer, got {value!r}")
    return value


def require_schema(data, key, expected):
    if data.get(key) != expected:
        raise ValueError(f"expected {expected}, got {data.get(key)!r}")


def activity(sources, end):
    """固定 dev SHA，按完整 UTC 小时分别查询可达提交数量，不使用浅克隆或 Live 样本。"""
    start = parse_time(sources["activity_start"])
    if start.minute or start.second or start.microsecond or end <= start:
        raise ValueError("activity requires an hourly UTC start before the cutoff")
    repo, branch = sources["activity_repository"], sources["activity_branch"]
    sha = github(f"repos/{repo}/commits/{branch}")["sha"]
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
    live = public_json(s["live_inventory"])
    stream = public_json(s["live_stream"])
    catalog = public_json(s["pages_catalog"])
    ranking = public_json(s["pages_ranking"])
    publications = public_json(s["pages_publications"])
    for data, key, schema in ((live, "schema", "trureturing-live.v1"),
                              (stream, "schema", "trureturing-live-stream.v1"),
                              (catalog, "schema_version", "pages-research-catalog.v1"),
                              (ranking, "schema_version", "contribution-ranking.v4"),
                              (publications, "schema_version", "publication-index.v1")):
        require_schema(data, key, schema)
    if catalog["source_commit"] != ranking["source_commit"]:
        raise ValueError("Pages catalogue and ranking come from different source commits")
    families = catalog["families"]
    ids = {r["id"] for r in families}
    if len(ids) != len(families) or ids != {r["id"] for r in ranking["results"]}:
        raise ValueError("Pages catalogue and ranking IDs do not agree")
    kinds = Counter(r["kind"] for r in families)
    if set(kinds) - {"proved", "refuted"}:
        raise ValueError(f"unsupported Pages result kinds: {kinds}")
    math_repo = s["mathesis_repository"]
    math_sha = github(f"repos/{math_repo}/commits/{s['mathesis_ref']}")["sha"]
    base = f"https://raw.githubusercontent.com/{math_repo}/{math_sha}"
    math = public_json(base + "/stats.json")
    snapshot = public_json(base + "/snapshot.json")
    if math["snapshot_time"] != snapshot["time"]:
        raise ValueError("Mathesis stats and snapshot times do not agree")
    for key in ("public_papers", "papers_with_doi", "papers_with_lean_source", "registered_statements"):
        integer(math[key])
    if max(math["papers_with_doi"], math["papers_with_lean_source"]) > math["public_papers"]:
        raise ValueError("Mathesis paper subsets exceed the public-paper count")
    notes = publications["notes"]
    if len({n["id"] for n in notes}) != len(notes):
        raise ValueError("duplicate publication note IDs")
    approved = "https://mathesis-omega-research.apps.chrono-ai.fun/papers/"
    if any(not n["mathesis_url"].startswith(approved) or "version=" not in n["mathesis_url"] for n in notes):
        raise ValueError("publication notes require exact Mathesis version links")
    return dict(observed_at=stamp(datetime.now(timezone.utc)),
                live=dict(at=live["collected_at"], repositories=sum(r.get("available") is True for r in live["repositories"]),
                          departments=len(stream["organization"]["departments"]), publication_sha=stream["publication_sha"],
                          stream_at=stream["observed_at"]),
                pages=dict(sha=catalog["source_commit"], total=len(families), proved=kinds["proved"], refuted=kinds["refuted"],
                           top_ids=[r["id"] for r in ranking["results"][:3]]),
                mathesis=dict(sha=math_sha, **math),
                publications=dict(at=publications["updated_at"], notes=len(notes),
                                  problems=len({p for n in notes for p in n["problem_ids"]})),
                activity=activity(s, end))


def render(data, lang):
    a, p, m, n, live = (data[k] for k in ("activity", "pages", "mathesis", "publications", "live"))
    days, hours = divmod(a["hours"], 24)
    pct = a["active_hours"] * 100 / a["hours"]
    live_at, activity_end, math_at = (display_time(v, lang) for v in (live["at"], a["end"], m["snapshot_time"]))
    if lang == "zh":
        return {
            "live": f'截至 **{live_at}**，Live 公共目录中可访问的仓库为 **{live["repositories"]} 个**，研究空间站展示 **{live["departments"]} 个部门**之间的协作。',
            "activity": f'**持续运行的研究记录。** 从 **2026 年 10 月 28 日 00:00 UTC** 起，到 **{activity_end}**，这条研究记录已延续 **{days} 天 {hours} 小时**，其中 **{a["active_hours"]:,} / {a["hours"]:,} 个完整 UTC 小时有提交记录（{pct:.1f}%）**。按 `the-omega-institute/trureturing` 的 `dev` 主线快照 `{a["sha"][:8]}`，以 UTC 提交时间统计，同期累计 **{a["commits"]:,} 次提交**，每小时提交数中位数为 **{a["median"]:g} 次**；GitHub 记录 **{a["merged_prs"]:,} 个 PR 合入 `dev`**，日均约 **{a["prs_per_day"]:,} 个**。',
            "pages": f'Pages 的公开成果目录在源提交 `{p["sha"][:8]}` 的发布快照中展示了 **{p["total"]:,} 项数学题解**，其中 **{p["proved"]:,} 项证明**、**{p["refuted"]:,} 项反驳**。每项结果对应一个问题及其精确陈述和证明材料。',
            "mathesis": f'Mathesis 的 **{math_at}** 目录快照收录 **{m["public_papers"]:,} 篇公开论文**，其中 **{m["papers_with_doi"]:,} 篇有 DOI、{m["papers_with_lean_source"]:,} 篇关联 Lean 源码**，登记 **{m["registered_statements"]:,} 条结构化数学陈述**。读者可以从论文定位到具体命题、源文和证明材料。',
            "publications": f'公开出版索引已把 **{n["notes"]:,} 份研究短文**关联到 **{n["problems"]:,} 个不同的研究问题**，每份短文都链接到 Mathesis 的确切版本。一个新读者可以从论文进入问题，从问题找到证据，再把它用到自己的研究中。'
        }
    return {
        "live": f'As of **{live_at}**, the Live public inventory includes **{live["repositories"]} accessible repositories**, while the research station presents collaboration across **{live["departments"]} departments**.',
        "activity": f'**Continuous research activity.** From **October 28, 2026 at 00:00 UTC** through **{activity_end}**, the record spans **{days} days and {hours} hours**, with commits in **{a["active_hours"]:,} / {a["hours"]:,} complete UTC hours ({pct:.1f}%)**. The `dev` history of `the-omega-institute/trureturing` at snapshot `{a["sha"][:8]}`, grouped by UTC committer timestamp, recorded **{a["commits"]:,} commits** over that period, with a median of **{a["median"]:g} commits per hour**. GitHub recorded **{a["merged_prs"]:,} PRs merged into `dev`** during the same period, averaging approximately **{a["prs_per_day"]:,} per day**.',
        "pages": f'The public Pages catalogue displays **{p["total"]:,} mathematical problem resolutions** in its release snapshot from source commit `{p["sha"][:8]}`, including **{p["proved"]:,} proofs** and **{p["refuted"]:,} refutations**. Each result retains its question, exact statement and proof materials.',
        "mathesis": f'The Mathesis catalogue snapshot at **{math_at}** contains **{m["public_papers"]:,} public papers**, including **{m["papers_with_doi"]:,} with DOIs** and **{m["papers_with_lean_source"]:,} linked to Lean source**, with **{m["registered_statements"]:,} registered mathematical statements**. Readers can trace a paper to individual claims, its source text and supporting materials.',
        "publications": f'The public publication index connects **{n["notes"]:,} research notes** to **{n["problems"]:,} distinct research questions**, with every note linking to an exact Mathesis version. A reader can move from a paper to its question, inspect the evidence and use the result in further research.'
    }


def replace_block(text, key, body):
    begin, end = f"<!-- research-sync:{key}:begin -->", f"<!-- research-sync:{key}:end -->"
    if text.count(begin) != 1 or text.count(end) != 1:
        raise ValueError(f"expected exactly one {key} block")
    before, rest = text.split(begin)
    _, after = rest.split(end)
    return before + begin + "\n" + body + "\n" + end + after


def update(config, data, root=ROOT, write=False):
    # 先准备两种语言的全部变更；来源失败或缺标记时不覆盖任何正文。
    # 每个目标章节只写它登记的区块；同一区块在各卷使用同一段统计文字。
    changes = {}
    for lang in ("zh", "en"):
        rendered = render(data, lang)
        for target in config["targets"]:
            path = root / target["book"] / lang / target["chapter"]
            before = text = path.read_text()
            for key in target["blocks"]:
                evidence = {"observed_at": data["observed_at"], **{k: v for k, v in data[key].items() if k in ("sha", "at", "publication_sha", "stream_at", "snapshot_time", "start", "end")}}
                text = replace_block(text, key, rendered[key] + "\n<!-- research-sync:evidence " + json.dumps(evidence) + " -->")
            if text != before:
                changes[path] = text
    if write:
        for path, text in changes.items():
            path.write_text(text)
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="写入指定统计区块；默认只输出数据")
    args = parser.parse_args()
    config = json.loads(CONFIG.read_text())
    cutoff = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    data = collect(config, cutoff)
    changes = update(config, data, write=args.write)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    print(f"{'updated' if args.write else 'would update'} {len(changes)} chapter files", file=sys.stderr)
    if data["pages"]["top_ids"] != config["selected_examples"]:
        print("Pages 排序前三项已变化；请人工复核例子，现有数学解释保持原文。", file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
        print(f"research-sync failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
