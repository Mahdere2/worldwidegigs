"""Validate WorldwideGigs listing data before publication.

Usage:
    python3 scripts/validate.py
    python3 scripts/validate.py --as-of 2026-12-20

The default run checks freshness against today. The dated run checks the
same rules as of a fixed date, which keeps continuous integration stable
for code changes while the scheduled freshness workflow still fails when
listings go stale.
"""

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse

ROOT = Path(__file__).resolve().parents[1]
LOGO_DIR = (ROOT / "assets" / "logos").resolve()
SHERIF_MICRO1_REF = "40f643d1-e745-4365-98a7-b1260fe02641"
MAX_AGE_DAYS = 14

REQUIRED = [
    "title",
    "platform",
    "pay_type",
    "category",
    "apply_url",
    "description",
    "eligibility",
    "eligibility_group",
    "pay_band",
    "link_type",
    "checked_date",
]
OPTIONAL = ["pay", "hours", "contract_type", "logo", "closing_date", "note"]
KNOWN_FIELDS = set(REQUIRED) | set(OPTIONAL)
GROUPS = {"nigeria", "worldwide", "not_confirmed"}
BANDS = {"under_10", "band_10_25", "band_25_50", "band_50_plus", "salary", "other", "unstated"}
CATEGORIES = {"AI training", "software engineering", "data", "platform", "other"}
PAY_TYPES = {"hourly", "per task", "salary", "other"}
LINK_TYPES = {"referral", "direct"}
REFERRAL_PARAMS = {"referralCode", "referral_code", "ref", "affiliate", "affiliate_id"}
VISIBLE_FIELDS = ["title", "platform", "pay", "description", "eligibility", "note", "hours", "contract_type"]
LOGO_PATTERN = re.compile(r"^assets/logos/[A-Za-z0-9._-]+\.(png|svg|jpg|jpeg|webp|ico)$")
UNSAFE_SVG = re.compile(
    r"<\s*(script|foreignObject|iframe|image|use)\b|\bon\w+\s*=|javascript\s*:|href\s*=\s*[\"']\s*https?:",
    re.IGNORECASE,
)


def _parse_date(value):
    return date.fromisoformat(value)


def _normalised_url(url):
    """Return a duplicate detection key that ignores host case and one trailing slash."""
    parsed = urlparse(url)
    path = parsed.path.rstrip("/") or "/"
    query = urlencode(sorted(parse_qsl(parsed.query, keep_blank_values=True)))
    return (parsed.scheme.lower(), (parsed.hostname or "").lower(), path, query)


def _check_logo(label, logo, errors):
    if logo is None:
        return
    if not isinstance(logo, str) or not LOGO_PATTERN.match(logo):
        errors.append(f"{label}: logo must be a local file under assets/logos")
        return
    path = (ROOT / logo).resolve()
    if LOGO_DIR not in path.parents:
        errors.append(f"{label}: logo path escapes assets/logos")
        return
    if not path.is_file():
        errors.append(f"{label}: logo file missing")
        return
    if path.suffix.lower() == ".svg":
        text = path.read_text(encoding="utf-8", errors="replace")
        if UNSAFE_SVG.search(text):
            errors.append(f"{label}: logo svg contains script or event handler content")


def validate(data, today=None):
    """Return a list of validation errors. An empty list means valid."""
    errors = []
    today = today or date.today()
    if not isinstance(data, dict):
        return ["data must be an object"]
    jobs = data.get("listings")
    if not isinstance(jobs, list) or not jobs:
        return ["listings must be a nonempty list"]

    updated = None
    try:
        updated = _parse_date(data.get("last_updated", ""))
        if updated > today:
            errors.append("last_updated is in future")
        if (today - updated).days > MAX_AGE_DAYS:
            errors.append("last_updated is stale")
    except (TypeError, ValueError):
        errors.append("bad last_updated date")

    seen = {}
    for index, job in enumerate(jobs, 1):
        if not isinstance(job, dict):
            errors.append(f"listing {index}: must be an object")
            continue
        title = job.get("title")
        label = title if isinstance(title, str) and title else f"listing {index}"

        unknown = sorted(set(job) - KNOWN_FIELDS)
        if unknown:
            errors.append(f"{label}: unknown fields {', '.join(unknown)}")
        for field in REQUIRED:
            value = job.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{label}: missing {field}")
        for field in OPTIONAL:
            value = job.get(field)
            if value is not None and not isinstance(value, str):
                errors.append(f"{label}: {field} must be text or null")

        if job.get("eligibility_group") not in GROUPS:
            errors.append(f"{label}: bad eligibility group")
        if job.get("pay_band") not in BANDS:
            errors.append(f"{label}: bad pay band")
        if job.get("category") not in CATEGORIES:
            errors.append(f"{label}: bad category")
        if job.get("pay_type") not in PAY_TYPES:
            errors.append(f"{label}: bad pay type")
        if job.get("link_type") not in LINK_TYPES:
            errors.append(f"{label}: bad link type")

        url = job.get("apply_url")
        if isinstance(url, str) and url.strip():
            if any(char.isspace() or ord(char) < 32 for char in url):
                errors.append(f"{label}: apply url contains whitespace or control characters")
            parsed = urlparse(url)
            hostname = (parsed.hostname or "").lower()
            if parsed.scheme != "https" or not hostname:
                errors.append(f"{label}: apply url must be https")
            if parsed.username or parsed.password:
                errors.append(f"{label}: apply url must not contain credentials")
            key = _normalised_url(url)
            if key in seen:
                errors.append(f"{label}: duplicate apply url also used by {seen[key]}")
            seen[key] = label
            refs = [
                value
                for name, value in parse_qsl(parsed.query, keep_blank_values=True)
                if name in REFERRAL_PARAMS
            ]
            fragment_refs = [
                value
                for name, value in parse_qsl(parsed.fragment, keep_blank_values=True)
                if name in REFERRAL_PARAMS
            ]
            if fragment_refs:
                errors.append(f"{label}: apply url carries a referral parameter in its fragment")
            if job.get("link_type") == "referral":
                if job.get("platform") != "micro1" or refs != [SHERIF_MICRO1_REF]:
                    errors.append(f"{label}: referral link is not the known WorldwideGigs micro1 link")
            elif refs:
                errors.append(f"{label}: direct link carries a referral parameter")
            if hostname == "expertwoka.com" or hostname.endswith(".expertwoka.com"):
                errors.append(f"{label}: aggregator link not allowed")

        checked = None
        try:
            checked = _parse_date(job.get("checked_date", ""))
            if (today - checked).days > MAX_AGE_DAYS:
                errors.append(f"{label}: checked date is stale")
            if checked > today:
                errors.append(f"{label}: checked date is in future")
            if updated and checked > updated:
                errors.append(f"{label}: checked date is after last_updated")
        except (TypeError, ValueError):
            errors.append(f"{label}: bad checked date")

        if job.get("closing_date"):
            try:
                closing = _parse_date(job["closing_date"])
                if checked and closing < checked:
                    errors.append(f"{label}: closing date is before checked date")
                if closing < today:
                    errors.append(f"{label}: closing date has passed")
            except (TypeError, ValueError):
                errors.append(f"{label}: bad closing date")

        if not job.get("pay") and job.get("pay_band") != "unstated":
            errors.append(f"{label}: unpaid listing must use unstated band")
        if job.get("pay") and job.get("pay_band") == "unstated":
            errors.append(f"{label}: paid listing cannot use unstated band")

        for field in VISIBLE_FIELDS:
            value = job.get(field)
            if isinstance(value, str) and re.search(r"[-–—]", value):
                errors.append(f"{label}: visible copy contains a dash in {field}")

        _check_logo(label, job.get("logo"), errors)

    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate WorldwideGigs listings.")
    parser.add_argument("--as-of", help="Check freshness as of this ISO date instead of today.")
    args = parser.parse_args(argv)
    today = _parse_date(args.as_of) if args.as_of else date.today()
    data = json.loads((ROOT / "data" / "jobs.json").read_text(encoding="utf-8"))
    errors = validate(data, today)
    if errors:
        print("\n".join(errors))
        return 1
    print(f"OK {len(data['listings'])} listings validated as of {today.isoformat()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
