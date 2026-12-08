from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
WORKFLOW = ROOT / ".github/workflows/pages.yml"


@unittest.skipUnless(SITE.is_dir(), "Static site directory is not part of CLI-only archive")
class SiteIntegrityTests(unittest.TestCase):
    def test_required_static_files_exist_and_decode_utf8(self):
        for name in ("index.html", "style.css", "app.js", ".nojekyll"):
            path = SITE / name
            self.assertTrue(path.is_file(), f"Missing site asset: {name}")
            path.read_text(encoding="utf-8")

    def test_all_repo_skills_are_indexed_in_product_site(self):
        app_js = (SITE / "app.js").read_text(encoding="utf-8")
        repo_skills = sorted(path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md"))
        self.assertGreaterEqual(len(repo_skills), 9)
        for skill in repo_skills:
            self.assertIn(f'"{skill}"', app_js, f"Skill missing from site/app.js: {skill}")

    def test_local_assets_resolve_without_external_script_or_stylesheet_cdns(self):
        html = (SITE / "index.html").read_text(encoding="utf-8")
        self.assertNotRegex(html, r'<script[^>]+src=["\']https?://')
        self.assertNotRegex(html, r'<link[^>]+rel=["\']stylesheet["\'][^>]+href=["\']https?://')
        for ref in re.findall(r'(?:href|src)=["\'](\./[^"\']+)["\']', html):
            target = (SITE / ref).resolve()
            self.assertTrue(target.is_file(), f"Missing local asset referenced by index.html: {ref}")

    def test_pages_workflow_targets_site_directory(self):
        self.assertTrue(WORKFLOW.is_file(), "Missing .github/workflows/pages.yml")
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("actions/upload-pages-artifact", text)
        self.assertIn("path: site", text)
        self.assertIn("actions/deploy-pages", text)


if __name__ == "__main__":
    unittest.main()
