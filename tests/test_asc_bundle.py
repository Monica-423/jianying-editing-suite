import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AscBundleTests(unittest.TestCase):
    def test_manifest_describes_nine_complete_suite_snapshots(self):
        manifest = json.loads((ROOT / "asc/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["protocol"], "ASC 2.0")
        self.assertEqual(len(manifest["suites"]), 9)
        self.assertEqual(len({entry["name"] for entry in manifest["suites"]}), 9)
        for entry in manifest["suites"]:
            suite = ROOT / "asc" / entry["path"]
            self.assertEqual(len(entry["revision"]), 40)
            source = json.loads((suite / "asc-source.json").read_text(encoding="utf-8"))
            self.assertEqual(source, {"name": entry["name"], "revision": entry["revision"]})
            self.assertTrue((suite / "asc.mjs").is_file())
            self.assertTrue((suite / "domain/adapter.mjs").is_file())
            self.assertTrue((suite / "lib/task.mjs").is_file())

    def test_release_includes_full_asc_trees(self):
        from scripts import release

        files = set(release.files())
        self.assertIn("asc/manifest.json", files)
        self.assertIn("docs/ASC_MAINTENANCE.md", files)
        manifest = json.loads((ROOT / "asc/manifest.json").read_text(encoding="utf-8"))
        for entry in manifest["suites"]:
            self.assertIn(f"asc/{entry['path']}/asc.mjs", files)
            self.assertIn(f"asc/{entry['path']}/domain/adapter.mjs", files)


if __name__ == "__main__":
    unittest.main()
