import io
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import research_sync as sync


class ResearchSyncTest(unittest.TestCase):
    def test_external_commands_receive_json_on_stdin_and_report_errors(self):
        with patch.object(sync.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, '{"ok":true}', '')) as run:
            self.assertEqual(sync.command_json(["gh", "api", "graphql", "--input", "-"], {"query": "Q"}), {"ok": True})
            self.assertEqual(json.loads(run.call_args.kwargs["input"]), {"query": "Q"})
            self.assertTrue(run.call_args.kwargs["check"])
            self.assertEqual(run.call_args.kwargs["timeout"], 120)
        for failure in (subprocess.TimeoutExpired("gh", 120), subprocess.CalledProcessError(1, "gh")):
            with patch.object(sync.subprocess, "run", side_effect=failure):
                with self.assertRaises(subprocess.SubprocessError):
                    sync.github("repos/public/repo")
        with patch.object(sync.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, '{"errors":["partial"]}', '')):
            with self.assertRaisesRegex(ValueError, "source reported errors"):
                sync.public_json("https://example.org/public.json")

    def activity(self, *, total=2, incomplete=False):
        self.queries = []

        def response(argv, payload):
            self.queries.append(payload["query"])
            rows = {"h0": {"totalCount": 2}, "h1": {"totalCount": 0}} if len(self.queries) == 1 else {"history": {"totalCount": total}}
            return {"data": {"repository": {"object": rows}}}

        with patch.object(sync, "github", side_effect=[{"sha": "a" * 40}, {"total_count": 3, "incomplete_results": incomplete}]), patch.object(sync, "command_json", side_effect=response):
            return sync.activity({"activity_repository": "o/r", "activity_branch": "dev", "activity_start": "2026-10-28T00:00:00Z"}, sync.parse_time("2026-10-28T02:00:00Z"))

    def test_missing_hour_is_reported_without_claiming_continuity(self):
        actual = self.activity()
        self.assertEqual((actual["hours"], actual["active_hours"], actual["commits"], actual["median"]), (2, 1, 2, 1))
        self.assertIn('until:"2026-10-28T00:59:59Z"', self.queries[0])
        self.assertIn('since:"2026-10-28T01:00:00Z"', self.queries[0])
        self.assertNotIn('since:"2026-10-28T02:00:00Z"', self.queries[0])
        self.assertIn('object(oid:"' + "a" * 40 + '")', self.queries[0])

    def test_activity_rejects_inconsistent_totals_and_partial_search(self):
        with self.assertRaisesRegex(ValueError, "full-window total"):
            self.activity(total=3)
        with self.assertRaisesRegex(ValueError, "PR search is incomplete"):
            self.activity(incomplete=True)

    def test_schema_change_is_not_silently_treated_as_empty_data(self):
        with self.assertRaisesRegex(ValueError, "expected public.v1"):
            sync.require_schema({"schema": "public.v2"}, "schema", "public.v1")
        for value in (True, -1, 2.5, None):
            with self.assertRaises(ValueError):
                sync.integer(value)

    def test_replacement_preserves_story_and_requires_one_marker_pair(self):
        source = "Nietzsche and RH remain.\n<!-- research-sync:x:begin -->\nold count\n<!-- research-sync:x:end -->\nMathesis is a research platform."
        actual = sync.replace_block(source, "x", "new count")
        self.assertTrue(actual.startswith("Nietzsche and RH remain.\n"))
        self.assertTrue(actual.endswith("Mathesis is a research platform."))
        self.assertNotIn("old count", actual)
        for broken in (source.replace(":end", ":missing"), source + "<!-- research-sync:x:begin -->"):
            with self.assertRaises(ValueError):
                sync.replace_block(broken, "x", "new count")

    def test_missing_english_marker_preserves_both_original_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for lang, body in (("zh", "<!-- research-sync:live:begin -->old<!-- research-sync:live:end -->"), ("en", "missing marker")):
                path = root / "book" / lang / "ch05-the-open-star.md"
                path.parent.mkdir(parents=True)
                path.write_text(body)
            before = {p: p.read_bytes() for p in root.rglob("*.md")}
            with patch.object(sync, "render", return_value={"live": "new"}):
                with self.assertRaises(ValueError):
                    sync.update({"targets": [{"book": "book", "chapter": "ch05-the-open-star.md", "blocks": ["live"]}]}, {"observed_at": "T", "live": {}}, root=root, write=True)
            self.assertEqual(before, {p: p.read_bytes() for p in before})


    def test_each_target_chapter_receives_only_its_registered_blocks(self):
        marker = "<!-- research-sync:{0}:begin -->old {0}<!-- research-sync:{0}:end -->"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            layout = {("one", "a.md"): ["live", "pages"], ("two", "b.md"): ["pages"]}
            for (book, chapter), keys in layout.items():
                for lang in ("zh", "en"):
                    path = root / book / lang / chapter
                    path.parent.mkdir(parents=True)
                    path.write_text("story stays\n" + "".join(marker.format(key) for key in keys))
            config = {"targets": [{"book": "one", "chapter": "a.md", "blocks": ["live"]},
                                  {"book": "two", "chapter": "b.md", "blocks": ["pages"]}]}
            data = {"observed_at": "T", "live": {"at": "L"}, "pages": {"sha": "P"}}
            with patch.object(sync, "render", side_effect=lambda _, lang: {"live": lang + " live", "pages": lang + " pages"}):
                changes = sync.update(config, data, root=root, write=True)
            self.assertEqual(len(changes), 4)
            one, two = (root / "one/zh/a.md").read_text(), (root / "two/en/b.md").read_text()
            self.assertIn("zh live", one)
            self.assertIn("old pages", one)
            self.assertIn("en pages", two)
            self.assertIn('"sha": "P"', two)
            self.assertTrue(one.startswith("story stays\n") and two.startswith("story stays\n"))


AT = "2026-12-09T15:40:00Z"
SHA, LEAN_SHA = "a" * 40, "b" * 40
OVERVIEW = {"updatedAt": AT, "totalProblems": 11, "unprovedProblems": 2,
            "provedProblems": 6, "disprovedProblems": 3, "inscribedDiscoverers": 4}


class SourceAndTargetTest(unittest.TestCase):

    def setUp(self):
        self.addCleanup(patch.stopall)
        self.run = patch.object(sync.subprocess, "run").start()

    @staticmethod
    def response(body):
        return subprocess.CompletedProcess([], 0, json.dumps(body), "")

    def test_live_uses_inventory_when_stream_transport_fails(self):
        inventory = {"schema": "trureturing-live.v1", "collected_at": AT,
                     "repositories": [{"available": True}, {"available": False}]}
        stream = {"schema": "trureturing-live-stream.v1",
                  "observed_at": AT, "organization": {"departments": [{"id": "research"}]}}
        sources = {"live_inventory": "https://example.org/inventory",
                   "live_stream": "https://example.org/stream"}
        self.run.side_effect = [self.response(inventory), self.response(stream)]
        self.assertEqual(sync.collect_live(sources),
                         dict(at=AT, repositories=1, stream_status="available", departments=1, stream_at=AT))
        self.assertEqual(self.run.call_args.args[0][-3:], ["--max-time", "10", sources["live_stream"]])
        for failure in (subprocess.CalledProcessError(56, "curl", stderr="connection reset"),
                        subprocess.TimeoutExpired("curl", 10)):
            with self.subTest(failure=failure), patch.object(sync.sys, "stderr", io.StringIO()):
                self.run.side_effect = [self.response(inventory), failure]
                result = sync.collect_live(sources)
                self.assertEqual(result, {"at": AT, "repositories": 1, "stream_status": "unavailable"})
                self.assertIn("Department data was unavailable", sync.render_live(result, "en"))
                self.assertIn("未取得发布流的部门数据", sync.render_live(result, "zh"))
        stream["organization"]["departments"] = {"research": {}}
        self.run.side_effect = [self.response(inventory), self.response(stream)]
        with self.assertRaisesRegex(ValueError, "departments"):
            sync.collect_live(sources)
        self.run.side_effect = [self.response(inventory | {"repositories": [{"available": "true"}]})]
        with self.assertRaisesRegex(ValueError, "available"):
            sync.collect_live(sources)

    def test_lean4human_overview_requires_balanced_typed_counts_and_timestamp(self):
        url = "https://lean4human.org/api/v1/problems/overview"
        self.run.return_value = self.response(OVERVIEW)
        self.assertEqual(sync.collect_lean4human(url), OVERVIEW)
        self.assertEqual(self.run.call_args.args[0][-1], url)
        for change in ({"totalProblems": 12}, {"inscribedDiscoverers": True},
                       {"updatedAt": "2026-12-09"}, {"provedProblems": -1}):
            with self.subTest(change=change):
                self.run.return_value = self.response(OVERVIEW | change)
                with self.assertRaises(ValueError):
                    sync.collect_lean4human(url)

    def test_monograph_counts_use_lock_at_each_pinned_book_revision(self):
        repos = ("the-omega-institute/trureturing-books", "the-omega-institute/mmm-books")
        lock = {"schema": "trureturing-books.lock.v1", "repo": "the-omega-institute/trureturing",
                "commit": LEAN_SHA, "branch": "dev",
                "declarations": {"A": {"kind": "theorem"}, "B": {"kind": "def"}}}

        def inputs(repo):
            return [self.response({"full_name": repo, "private": False, "default_branch": "main"}),
                    self.response({"sha": SHA})]

        self.run.side_effect = [*inputs(repos[0]), self.response(lock), *inputs(repos[1]),
                                self.response(lock | {"declarations": {"C": {"kind": "theorem"}}})]
        books = sync.collect_monographs(repos)
        self.assertEqual([(b["repo"], b["commit"], b["lean_commit"]) for b in books],
                         [(repo, SHA, LEAN_SHA) for repo in repos])
        self.assertEqual([(b["declarations"], b["theorems"]) for b in books], [(2, 1), (1, 1)])
        for index, repo in enumerate(repos):
            self.assertEqual(self.run.call_args_list[index * 3 + 1].args[0][-1], f"repos/{repo}/commits/main")
            self.assertEqual(self.run.call_args_list[index * 3 + 2].args[0][-1],
                             f"https://raw.githubusercontent.com/{repo}/{SHA}/trureturing.lock.json")
        for invalid in (lock | {"declarations": []}, lock | {"commit": "c1234"},
                        lock | {"declarations": {"A": {"kind": None}}},
                        lock | {"mode": "lean-source"}):
            with self.subTest(invalid=invalid):
                self.run.side_effect = [*inputs(repos[0]), self.response(invalid)]
                with self.assertRaises(ValueError):
                    sync.collect_monographs(repos[:1])

    def test_ecosystem_reports_public_count_and_resolves_an_annotated_tag(self):
        org, repo = "ChronoAIProject", "ChronoAIProject/NyxID"
        organization = self.response({"login": org, "public_repos": 42, "total_private_repos": 60})
        public = self.response({"full_name": repo, "private": False, "default_branch": "main"})
        release = self.response({"tag_name": "v1.0.0", "draft": False, "prerelease": False})
        ref = self.response({"ref": "refs/tags/v1.0.0", "object": {"type": "tag", "sha": LEAN_SHA}})
        annotated = self.response({"sha": LEAN_SHA, "object": {"type": "commit", "sha": SHA}})
        self.run.side_effect = [organization, public, release, ref, annotated]
        self.assertEqual(sync.collect_ecosystem([org], [repo]), {
            "organizations": {org: 42},
            "releases": [{"repo": repo, "commit": SHA, "tag": "v1.0.0"}],
        })
        self.assertEqual([call.args[0][-1] for call in self.run.call_args_list],
                         [f"orgs/{org}", f"repos/{repo}", f"repos/{repo}/releases/latest",
                          f"repos/{repo}/git/ref/tags/v1.0.0", f"repos/{repo}/git/tags/{LEAN_SHA}"])
        missing = subprocess.CalledProcessError(1, "gh", stderr="gh: Not Found (HTTP 404)")
        self.run.side_effect = [organization, public, missing, self.response({"sha": SHA})]
        self.assertEqual(sync.collect_ecosystem([org], [repo])["releases"],
                         [{"repo": repo, "commit": SHA, "tag": None}])

    def test_ecosystem_rejects_private_data_and_api_errors(self):
        repo = "ChronoAIProject/NyxID"
        self.run.return_value = self.response({"full_name": repo, "private": True, "default_branch": "main"})
        with self.assertRaisesRegex(ValueError, "public repository"):
            sync.collect_release(repo)
        public = self.response({"full_name": repo, "private": False, "default_branch": "main"})
        for failure in (subprocess.CalledProcessError(1, "gh", stderr="gh: Forbidden (HTTP 403)"),
                        subprocess.TimeoutExpired("gh", 120)):
            self.run.side_effect = [public, failure]
            with self.assertRaises(subprocess.SubprocessError):
                sync.collect_release(repo)
        self.run.side_effect = None
        self.run.return_value = self.response({"login": "ChronoAIProject", "public_repos": False})
        with self.assertRaises(ValueError):
            sync.collect_ecosystem(["ChronoAIProject"], [repo])

    def test_real_targets_preview_and_update_preserve_bilingual_structure(self):
        config = json.loads(sync.CONFIG.read_text(encoding="utf-8"))
        data = {
            "observed_at": AT, "activity": dict(start=AT, end=AT, hours=10, active_hours=9,
                commits=33, median=3, merged_prs=1, prs_per_day=2, sha=SHA),
            "pages": dict(sha=SHA, total=7, proved=4, refuted=3),
            "mathesis": dict(snapshot_time=AT, public_papers=20, papers_with_doi=18,
                papers_with_lean_source=19, registered_statements=40, sha=SHA),
            "publications": dict(at=AT, notes=7, problems=9),
            "live": dict(at=AT, repositories=17, stream_status="available",
                stream_at=AT, departments=8),
            "ecosystem": dict(organizations={"ChronoAIProject": 42, "lean4human": 2},
                releases=[dict(repo="ChronoAIProject/NyxID", tag="v1.0.0", commit=SHA)]),
            "monographs": dict(books=[dict(repo="the-omega-institute/mmm-books", commit=SHA,
                lean_repo="the-omega-institute/trureturing", lean_commit=LEAN_SHA,
                declarations=42, theorems=40)]),
            "lean4human": OVERVIEW,
        }
        pattern = re.compile(r"<!-- research-sync:([a-z0-9]+):begin -->.*?"
                             r"<!-- research-sync:\1:end -->", re.S)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            originals = {}
            for target in config["targets"]:
                for lang in ("zh", "en"):
                    relative = Path(target["book"]) / lang / target["chapter"]
                    path = root / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes((sync.ROOT / relative).read_bytes())
                    originals[path] = path.read_text(encoding="utf-8")

            preview = sync.update(config, data, root=root)
            self.assertEqual(len(preview), 12)
            self.assertEqual(originals, {p: p.read_text(encoding="utf-8") for p in originals})
            self.assertEqual(sync.update(config, data, root=root, write=True), preview)
            self.assertEqual(sync.update(config, data, root=root, write=True), {})
            for target in config["targets"]:
                expected = target["blocks"]
                for lang in ("zh", "en"):
                    path = root / target["book"] / lang / target["chapter"]
                    new = path.read_text(encoding="utf-8")
                    self.assertEqual(new, preview[path])
                    self.assertEqual(pattern.sub("", new), pattern.sub("", originals[path]))
                    self.assertEqual(pattern.findall(new), expected)
                    for key in expected:
                        self.assertIn(sync.render(data, lang)[key], new)

    def test_replacement_detects_reversed_or_nested_markers(self):
        begin, end = "<!-- research-sync:x:begin -->", "<!-- research-sync:x:end -->"
        for source in (end + begin, begin + "<!-- research-sync:y:begin -->" + end):
            with self.assertRaises(ValueError):
                sync.replace_block(source, "x", "new")


if __name__ == "__main__":
    unittest.main()
