import json
from pathlib import Path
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


if __name__ == "__main__":
    unittest.main()
