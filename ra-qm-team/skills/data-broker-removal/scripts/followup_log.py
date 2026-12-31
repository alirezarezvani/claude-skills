#!/usr/bin/env python3
"""Follow-up log: track removal requests to data brokers against their legal deadlines.

Reads a CSV or JSON log of requests the user has sent and works out, for each
one, the statutory deadline, how many days are left, and what to do next
(reminder, complaint to the regulator, or re-check the listing). It only reads
the log; it never contacts a site.

Deadlines used:
  eu, se, uk  erasure   one calendar month from sending; three months if the site extended
  us-ca       opt-out   15 business days (11 CCR 7026(f)(1))
  us-ca       delete    confirm in 10 business days; answer in 45 days, 90 if extended (11 CCR 7021)
  other       any       45-day check-in (not a legal deadline)

Business days skip weekends only, not public holidays. The legal clock runs
from when the site received the request; the sent date is used as a stand-in.

Log columns: site, region, request, sent_on (YYYY-MM-DD), status
(waiting | extended | answered | removed | refused). Personal details don't
belong in the log: use the site name, not the listing link.

CCPA delete requests also get confirm_receipt_by (10 business days, 11 CCR
7021(a)). Once that date has passed and the status is still "waiting", the
state is "check": ask the site whether it got the request. It doesn't change
the exit code.

Exit codes: 0 = nothing due, 1 = something overdue, refused or due soon
(the "state" of each request in --json tells these apart), 2 = invalid input.
If any row is invalid the exit code is 2, even though the valid rows are still
assessed and printed.
"""

import argparse
import calendar
import csv
import datetime as dt
import io
import json
import os
import sys

STATUSES = ("waiting", "extended", "answered", "removed", "refused")
REGIONS = ("eu", "se", "uk", "us-ca", "other")

COMPLAIN = {
    "eu": "Complain to your national data protection authority (list: https://www.edpb.europa.eu/about-edpb/about-edpb/members_en).",
    "se": "Complain to IMY with the request and proof that you asked and waited a month (https://www.imy.se/privatperson/utfora-arenden/lamna-ett-klagomal/).",
    "uk": "Complain to the company first (DPA 2018 s. 164A: it must acknowledge within 30 days), then to the ICO (https://ico.org.uk/make-a-complaint/data-protection-complaints/).",
    "us-ca": "Complain to CalPrivacy (https://cppa.ca.gov/webapplications/complaint).",
    "other": "Check the listing again and repeat the site's own opt-out. Look up the state or national privacy regulator.",
}

SAMPLE_CSV = """site,region,request,sent_on,status
Ratsit,se,erasure,2026-10-20,waiting
192.com,uk,erasure,2026-11-25,waiting
Spokeo,us-ca,opt-out,2026-11-10,waiting
Whitepages,us-ca,delete,2026-10-01,extended
MrKoll,se,erasure,2026-09-15,refused
ThatsThem,other,opt-out,2026-11-28,removed
"""
SAMPLE_AS_OF = "2026-12-03"


def add_months(d, months):
    """Same day N months later; the last day of the month if that day doesn't exist."""
    m = d.month - 1 + months
    y, m = d.year + m // 12, m % 12 + 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def add_business_days(d, n):
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def deadline(region, request, sent, extended):
    """Return (due date, basis, extra dict) or raise ValueError."""
    if region in ("eu", "se", "uk"):
        if request != "erasure":
            raise ValueError(f"request '{request}' is not tracked for {region}; use erasure")
        months = 3 if extended else 1
        law = "UK GDPR Art. 12(3)/12A" if region == "uk" else "GDPR Art. 12(3)"
        return add_months(sent, months), f"{law}: {'one month + two-month extension' if extended else 'one month'}", {}
    if region == "us-ca":
        if request == "opt-out":
            return add_business_days(sent, 15), "11 CCR 7026(f)(1): 15 business days", {}
        if request == "delete":
            days = 90 if extended else 45
            return (sent + dt.timedelta(days=days), f"11 CCR 7021: {days} calendar days",
                    {"confirm_receipt_by": add_business_days(sent, 10).isoformat()})
        raise ValueError(f"request '{request}' is not tracked for us-ca; use opt-out or delete")
    return sent + dt.timedelta(days=45), "45-day check-in (no legal deadline in this tool)", {}


def load_rows(path, text=None):
    if text is None:
        if not os.path.isfile(path):
            raise ValueError(f"log file not found: {path}")
        with open(path, encoding="utf-8-sig") as f:
            text = f.read()
        is_json = path.lower().endswith(".json")
    else:
        is_json = False
    if is_json:
        data = json.loads(text)
        rows = data.get("requests", []) if isinstance(data, dict) else data
        if not isinstance(rows, list):
            raise ValueError("JSON log must be a list of requests or {\"requests\": [...]}")
        if not all(isinstance(r, dict) for r in rows):
            raise ValueError("each request in the JSON log must be an object")
        return rows
    return list(csv.DictReader(io.StringIO(text)))


def assess(rows, as_of, soon_days):
    items, errors = [], []
    for i, r in enumerate(rows, 1):
        site = str(r.get("site", "")).strip() or f"row {i}"
        region = str(r.get("region", "")).strip().lower()
        request = str(r.get("request", "")).strip().lower()
        status = str(r.get("status", "waiting")).strip().lower() or "waiting"
        try:
            if region not in REGIONS:
                raise ValueError(f"region must be one of {', '.join(REGIONS)}")
            if status not in STATUSES:
                raise ValueError(f"status must be one of {', '.join(STATUSES)}")
            sent = dt.date.fromisoformat(str(r.get("sent_on", "")).strip())
            due, basis, extra = deadline(region, request, sent, status == "extended")
        except ValueError as e:
            errors.append(f"{site}: {e}")
            continue
        days_left = (due - as_of).days
        if status == "removed":
            state, action = "closed", "Check the listing again in about three months; listings can come back."
        elif status == "answered":
            state, action = "check", "Open the listing and confirm it is gone before marking it removed."
        elif status == "refused":
            state, action = "refused", "If they didn't say which exception they rely on, ask. Then: " + COMPLAIN[region]
        elif days_left < 0:
            reminder = "Send one reminder, then: " if region in ("eu", "se") else ""
            state, action = "overdue", reminder + COMPLAIN[region]
        elif days_left <= soon_days:
            state, action = "due-soon", "Watch the inbox and the spam folder; check the listing on the due date."
        elif status == "waiting" and extra.get("confirm_receipt_by", "9999-12-31") < as_of.isoformat():
            state, action = "check", (f"The site had to confirm receipt by {extra['confirm_receipt_by']} (11 CCR 7021(a)). "
                                      "If it hasn't, ask whether it got the request. The answer is still due on the due date.")
        else:
            state, action = "ok", "Wait. Nothing to do yet."
        item = {"site": site, "region": region, "request": request, "sent_on": sent.isoformat(),
                "status": status, "due": due.isoformat(), "days_left": days_left,
                "basis": basis, "state": state, "next_action": action}
        item.update(extra)
        items.append(item)
    order = {"overdue": 0, "refused": 1, "due-soon": 2, "check": 3, "ok": 4, "closed": 5}
    items.sort(key=lambda x: (order[x["state"]], x["due"]))
    return items, errors


def main():
    p = argparse.ArgumentParser(description="Track data broker removal requests against their legal deadlines.")
    p.add_argument("--log", help="CSV or JSON request log")
    p.add_argument("--as-of", help="date to check against, YYYY-MM-DD (default: today)")
    p.add_argument("--soon-days", type=int, default=7, help="flag requests due within this many days (default 7)")
    p.add_argument("--template", action="store_true", help="print an empty CSV log to start from")
    p.add_argument("--sample", action="store_true", help="run on an embedded sample log (as of 2026-12-03)")
    p.add_argument("--output", choices=["text", "json"], default="text", help="output format")
    p.add_argument("--json", action="store_true", help="same as --output json")
    args = p.parse_args()
    as_json = args.json or args.output == "json"

    if args.template:
        print("site,region,request,sent_on,status")
        return 0
    try:
        as_of = dt.date.fromisoformat(args.as_of or (SAMPLE_AS_OF if args.sample else dt.date.today().isoformat()))
        if args.sample:
            rows = load_rows(None, SAMPLE_CSV)
        elif args.log:
            rows = load_rows(args.log)
        else:
            raise ValueError("give --log FILE, --sample or --template")
    except (ValueError, json.JSONDecodeError) as e:
        msg = {"error": str(e)}
        print(json.dumps(msg, indent=2) if as_json else f"error: {e}", file=sys.stdout if as_json else sys.stderr)
        return 2

    items, errors = assess(rows, as_of, args.soon_days)
    counts = {}
    for it in items:
        counts[it["state"]] = counts.get(it["state"], 0) + 1
    result = {"as_of": as_of.isoformat(), "counts": counts, "requests": items, "errors": errors,
              "notes": ["Business days skip weekends only, not public holidays.",
                        "The legal clock runs from receipt; the sent date is used as a stand-in."]}
    if errors:
        code = 2
    elif any(it["state"] in ("overdue", "refused", "due-soon") for it in items):
        code = 1
    else:
        code = 0

    if as_json:
        print(json.dumps(result, indent=2))
        return code
    print(f"Request log as of {result['as_of']}: " + ", ".join(f"{v} {k}" for k, v in counts.items()))
    print()
    print(f"{'Site':<14} {'Region':<6} {'Request':<8} {'Sent':<10} {'Due':<10} {'Left':>5}  State")
    for it in items:
        print(f"{it['site'][:14]:<14} {it['region']:<6} {it['request']:<8} {it['sent_on']} {it['due']} {it['days_left']:>5}  {it['state']}")
    print()
    for it in items:
        if it["state"] not in ("ok", "closed"):
            print(f"- {it['site']}: {it['next_action']}")
    for e in errors:
        print(f"ERROR: {e}")
    for n in result["notes"]:
        print(f"Note: {n}")
    return code


if __name__ == "__main__":
    sys.exit(main())
