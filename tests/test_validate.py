"""Tests for the WorldwideGigs listing validator."""

import copy
import json
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate import validate  # noqa: E402

DATA = json.loads((ROOT / "data" / "jobs.json").read_text(encoding="utf-8"))
TODAY = date.fromisoformat(DATA["last_updated"])


def fresh():
    return copy.deepcopy(DATA)


def first(data, link_type):
    return next(job for job in data["listings"] if job["link_type"] == link_type)


class ValidateTests(unittest.TestCase):
    def test_current_data_valid(self):
        self.assertEqual(validate(DATA, TODAY), [])

    def test_unknown_referral_rejected(self):
        data = fresh()
        job = first(data, "direct")
        separator = "&" if "?" in job["apply_url"] else "?"
        job["apply_url"] += separator + "ref=someoneelse"
        self.assertTrue(validate(data, TODAY))

    def test_affiliate_parameter_rejected_on_direct_link(self):
        data = fresh()
        job = first(data, "direct")
        separator = "&" if "?" in job["apply_url"] else "?"
        job["apply_url"] += separator + "affiliate_id=someoneelse"
        self.assertTrue(validate(data, TODAY))

    def test_referral_in_fragment_rejected(self):
        data = fresh()
        job = first(data, "direct")
        job["apply_url"] += "#ref=someoneelse"
        self.assertTrue(validate(data, TODAY))

    def test_referral_must_be_known_micro1_link(self):
        data = fresh()
        job = first(data, "referral")
        job["apply_url"] = job["apply_url"].replace("40f643d1", "00000000")
        self.assertTrue(validate(data, TODAY))

    def test_duplicate_url_rejected(self):
        data = fresh()
        data["listings"][1]["apply_url"] = data["listings"][0]["apply_url"]
        self.assertTrue(validate(data, TODAY))

    def test_duplicate_url_with_trailing_slash_rejected(self):
        data = fresh()
        url = data["listings"][0]["apply_url"]
        data["listings"][1]["apply_url"] = url.rstrip("/") + "/"
        self.assertTrue(validate(data, TODAY))

    def test_stale_listing_rejected(self):
        data = fresh()
        stale = TODAY - timedelta(days=30)
        data["listings"][0]["checked_date"] = stale.isoformat()
        self.assertTrue(validate(data, TODAY))

    def test_checked_date_after_last_update_rejected(self):
        data = fresh()
        data["listings"][0]["checked_date"] = (TODAY + timedelta(days=1)).isoformat()
        self.assertTrue(validate(data, TODAY + timedelta(days=1)))

    def test_closing_date_before_checked_date_rejected(self):
        data = fresh()
        job = data["listings"][0]
        checked = date.fromisoformat(job["checked_date"])
        job["closing_date"] = (checked - timedelta(days=1)).isoformat()
        self.assertTrue(validate(data, TODAY))

    def test_http_apply_url_rejected(self):
        data = fresh()
        job = first(data, "direct")
        job["apply_url"] = job["apply_url"].replace("https://", "http://", 1)
        self.assertTrue(validate(data, TODAY))

    def test_apply_url_with_credentials_rejected(self):
        data = fresh()
        job = first(data, "direct")
        job["apply_url"] = job["apply_url"].replace("https://", "https://user:pass@", 1)
        self.assertTrue(validate(data, TODAY))

    def test_aggregator_subdomain_rejected(self):
        data = fresh()
        job = first(data, "direct")
        job["apply_url"] = "https://jobs.expertwoka.com/role/1"
        self.assertTrue(validate(data, TODAY))

    def test_logo_path_traversal_rejected(self):
        data = fresh()
        data["listings"][0]["logo"] = "../LICENSE"
        self.assertTrue(validate(data, TODAY))

    def test_external_logo_rejected(self):
        data = fresh()
        data["listings"][0]["logo"] = "https://example.com/logo.png"
        self.assertTrue(validate(data, TODAY))

    def test_unknown_field_rejected(self):
        data = fresh()
        data["listings"][0]["salary_guess"] = "$100 per hour"
        self.assertTrue(validate(data, TODAY))

    def test_non_text_required_field_rejected_without_crashing(self):
        data = fresh()
        data["listings"][0]["apply_url"] = 12345
        self.assertTrue(validate(data, TODAY))

    def test_dash_in_visible_copy_rejected(self):
        data = fresh()
        data["listings"][0]["description"] += " Part-time role."
        self.assertTrue(validate(data, TODAY))

    def test_required_platforms_present(self):
        platforms = {job["platform"] for job in DATA["listings"]}
        self.assertTrue({"Mercor", "micro1", "Turing", "Begun"} <= platforms)

    def test_no_us_only_or_aggregator(self):
        self.assertTrue(all(job["eligibility_group"] != "us_only" for job in DATA["listings"]))
        self.assertTrue(all("expertwoka" not in job["apply_url"] for job in DATA["listings"]))


if __name__ == "__main__":
    unittest.main()
