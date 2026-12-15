import json, re, sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse, parse_qs
ROOT=Path(__file__).resolve().parents[1]
SHERIF_MICRO1_REF="40f643d1-e745-4365-98a7-b1260fe02641"
REQUIRED=["title","platform","pay_type","category","apply_url","description","eligibility","eligibility_group","pay_band","link_type","checked_date"]
GROUPS={"nigeria","worldwide","not_confirmed"}
BANDS={"under_10","band_10_25","band_25_50","band_50_plus","salary","other","unstated"}
CATEGORIES={"AI training","software engineering","data","platform","other"}
PAY_TYPES={"hourly","per task","salary","other"}
def validate(data, today=None):
    errors=[]; today=today or date.today()
    jobs=data.get("listings")
    if not isinstance(jobs,list) or not jobs: return ["listings must be a nonempty list"]
    seen=set()
    try:
        updated=date.fromisoformat(data.get("last_updated",""))
        if updated>today: errors.append("last_updated is in future")
        if (today-updated).days>14: errors.append("last_updated is stale")
    except (TypeError,ValueError): errors.append("bad last_updated date")
    for i,j in enumerate(jobs,1):
        if not isinstance(j,dict):
            errors.append(f"listing {i}: must be an object"); continue
        label=j.get("title") or f"listing {i}"
        for f in REQUIRED:
            if not j.get(f): errors.append(f"{label}: missing {f}")
        if j.get("eligibility_group") not in GROUPS: errors.append(f"{label}: bad eligibility group")
        if j.get("pay_band") not in BANDS: errors.append(f"{label}: bad pay band")
        if j.get("category") not in CATEGORIES: errors.append(f"{label}: bad category")
        if j.get("pay_type") not in PAY_TYPES: errors.append(f"{label}: bad pay type")
        if j.get("link_type") not in {"referral","direct"}: errors.append(f"{label}: bad link type")
        url=j.get("apply_url",""); parsed=urlparse(url)
        if parsed.scheme!="https" or not parsed.netloc: errors.append(f"{label}: apply url must be https")
        if url in seen: errors.append(f"{label}: duplicate apply url")
        seen.add(url)
        qs=parse_qs(parsed.query)
        refs=qs.get("referralCode",[])+qs.get("ref",[])
        if j.get("link_type")=="referral":
            if j.get("platform")!="micro1" or refs!=[SHERIF_MICRO1_REF]: errors.append(f"{label}: referral link is not Sherif known micro1 link")
        elif refs: errors.append(f"{label}: direct link carries a referral parameter")
        if "expertwoka.com" in parsed.netloc: errors.append(f"{label}: aggregator link not allowed")
        try:
            checked=date.fromisoformat(j.get("checked_date",""))
            if (today-checked).days>14: errors.append(f"{label}: checked date is stale")
            if checked>today: errors.append(f"{label}: checked date is in future")
        except (TypeError,ValueError): errors.append(f"{label}: bad checked date")
        if j.get("closing_date"):
            try: date.fromisoformat(j["closing_date"])
            except (TypeError,ValueError): errors.append(f"{label}: bad closing date")
        if not j.get("pay") and j.get("pay_band")!="unstated": errors.append(f"{label}: unpaid listing must use unstated band")
        if j.get("pay") and j.get("pay_band")=="unstated": errors.append(f"{label}: paid listing cannot use unstated band")
        for field in ["title","platform","pay","description","eligibility","note","hours","contract_type"]:
            value=j.get(field)
            if value and re.search(r"[-–—]",str(value)): errors.append(f"{label}: visible copy contains a dash in {field}")
        logo=j.get("logo")
        if logo and not (ROOT/logo).exists(): errors.append(f"{label}: logo file missing")
    return errors
if __name__=="__main__":
    data=json.loads((ROOT/"data/jobs.json").read_text())
    errors=validate(data)
    if errors:
        print("\n".join(errors)); sys.exit(1)
    print(f"OK {len(data['listings'])} listings validated")
