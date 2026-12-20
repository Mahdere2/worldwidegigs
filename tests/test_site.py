"""Static checks for the WorldwideGigs page, script and contributor files."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


class SiteTests(unittest.TestCase):
    def test_page_ids_match_script_ids(self):
        page = read("index.html")
        script = read("app.js")
        page_ids = set(re.findall(r'id="([^"]+)"', page))
        script_ids = set(re.findall(r'"([a-z][a-z0-9-]*)"', script.split("forEach")[0]))
        self.assertTrue(script_ids <= page_ids, f"script ids missing from page: {script_ids - page_ids}")

    def test_script_escapes_listing_text(self):
        script = read("app.js")
        self.assertIn("function esc(", script)
        self.assertIn("esc(job.title)", script)
        self.assertIn("esc(job.description)", script)

    def test_script_only_allows_https_apply_links(self):
        script = read("app.js")
        self.assertIn('url.protocol === "https:"', script)
        self.assertIn('rel="noopener noreferrer"', script)

    def test_script_only_allows_local_logos(self):
        script = read("app.js")
        self.assertIn("safeLogo", script)
        self.assertIn(r"assets\/logos\/", script)

    def test_referral_disclosure_is_on_the_page(self):
        page = read("index.html")
        self.assertIn("Referral link", page)
        self.assertIn("Direct apply", page)

    def test_contributor_files_exist(self):
        for relative in [
            "CONTRIBUTING.md",
            "CODE_OF_CONDUCT.md",
            "SECURITY.md",
            "LICENSE",
            ".github/pull_request_template.md",
            ".github/ISSUE_TEMPLATE/bug.yml",
            ".github/ISSUE_TEMPLATE/feature.yml",
            ".github/ISSUE_TEMPLATE/listing.yml",
            ".github/ISSUE_TEMPLATE/config.yml",
            ".github/workflows/ci.yml",
            ".github/workflows/freshness.yml",
        ]:
            self.assertTrue((ROOT / relative).is_file(), relative)

    def test_headings_have_no_dashes(self):
        for relative in ["README.md", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "SECURITY.md"]:
            for line in read(relative).splitlines():
                if line.startswith("#"):
                    heading = line.lstrip("#").strip()
                    self.assertNotRegex(heading, r"[-–—]", f"{relative}: {heading}")

    def test_ci_runs_tests_and_validator(self):
        workflow = read(".github/workflows/ci.yml")
        self.assertIn("unittest discover", workflow)
        self.assertIn("scripts/validate.py", workflow)
        self.assertIn("contents: read", workflow)


if __name__ == "__main__":
    unittest.main()
