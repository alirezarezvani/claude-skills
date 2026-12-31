#!/usr/bin/env python3
"""Request letter generator: draft a GDPR, UK GDPR or CCPA request to a data broker.

Draft only. The script prints a letter; the person reviews it and sends it
themselves. It never sends anything and makes no network calls.

Regions and requests:
  eu, se   erasure (GDPR Art. 17 + Art. 21 objection), id-pushback (Art. 12(6))
  uk       erasure (UK GDPR Art. 17 + Art. 21 objection), id-pushback
  us-ca    opt-out (CCPA 1798.120, no verification), delete (CCPA 1798.105)

Exit codes: 0 = letter drafted, 1 = drafted with warnings (check before
sending), 2 = invalid input.
"""

import argparse
import datetime as dt
import json
import re
import sys

VALID = {
    "eu": ("erasure", "id-pushback"),
    "se": ("erasure", "id-pushback"),
    "uk": ("erasure", "id-pushback"),
    "us-ca": ("opt-out", "delete"),
}
LAW = {"eu": "GDPR", "se": "GDPR", "uk": "UK GDPR", "us-ca": "CCPA"}

DEADLINE = {
    ("gdpr", "erasure"): "One month from receipt (Art. 12(3)); up to two more months if the site says so within the first month.",
    ("uk", "erasure"): "One month from receipt (UK GDPR Art. 12(3), 12A); up to two more months with notice. The clock starts once the site has any ID information it was entitled to ask for.",
    ("gdpr", "id-pushback"): "The original erasure deadline still runs: one month from the first request (Art. 12(3)).",
    ("uk", "id-pushback"): "The original erasure deadline: one month, counted from when the site has the ID information it was entitled to ask for.",
    ("us-ca", "opt-out"): "As soon as feasible, at most 15 business days (11 CCR 7026(f)(1)).",
    ("us-ca", "delete"): "Confirm receipt within 10 business days; answer within 45 calendar days, up to 90 with notice (11 CCR 7021).",
}

SOURCES = {
    "gdpr": ["GDPR Art. 12, 17, 19, 21: https://eur-lex.europa.eu/eli/reg/2016/679/oj"],
    "uk": [
        "UK GDPR Art. 12, 17, 21: https://www.legislation.gov.uk/eur/2016/679/contents",
        "Data (Use and Access) Act 2025 s. 76: https://www.legislation.gov.uk/ukpga/2025/18/section/76",
        "Data Protection Act 2018 s. 164A: https://www.legislation.gov.uk/ukpga/2018/12/section/164A",
    ],
    "us-ca": [
        "CCPA statute: https://cppa.ca.gov/pdf/20260101_ccpa_statute.pdf",
        "CCPA regulations (11 CCR 7021, 7022, 7026, 7060): https://cppa.ca.gov/regulations/pdf/ccpa_regs_coic.pdf",
    ],
}

PH_NAME = "[NAME AS SHOWN IN THE LISTING]"
PH_LINK = "[LINK TO THE LISTING]"

SAMPLE = {
    "region": "eu",
    "request": "erasure",
    "name": "Alex Example",
    "listing_url": "https://people-search.example/alex-example",
    "reason": "the page makes it easy to find my home",
}

PATTERNS = [
    ("an email address", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("a Swedish personal number", re.compile(r"\b(\d{8}|\d{6})[-+]\d{4}\b|\b(19|20)\d{10}\b")),
    ("a date", re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}[/.]\d{1,2}[/.]\d{2,4}\b")),
    ("a phone number", re.compile(r"\+?\d[\d ()-]{6,}\d")),
]


def check_new_data(field, value, patterns=PATTERNS):
    """Warn about each kind of detail in free text that the listing may not show.

    Patterns are tried in order. Text already matched by an earlier pattern is
    skipped, so a date or personal number isn't also reported as a phone number.
    """
    found, taken = [], []
    for label, rx in patterns:
        spans = [m.span() for m in rx.finditer(value)
                 if not any(m.start() < end and start < m.end() for start, end in taken)]
        if spans:
            taken += spans
            found.append(f"--{field} contains what looks like {label}. Use only what the listing already shows; remove it unless the listing shows it.")
    return found


def law_key(region):
    return "us-ca" if region == "us-ca" else ("uk" if region == "uk" else "gdpr")


def erasure_en(region, name, link, reason, date):
    uk = region == "uk"
    law = "the UK GDPR" if uk else "the GDPR"
    lines = [
        "Hello,", "",
        "I ask you to erase my personal data from your site. It concerns:", "",
        f"- Name as shown: {name}",
        f"- Page: {link}", "",
    ]
    if reason:
        lines += [f"I also object to this use of my data, for this reason: {reason}.", ""]
    lines += ["If you use my data for direct marketing, I object to that too.", ""]
    objections = "the objections under Article 21(1) and 21(2)" if reason else "the objection under Article 21(2)"
    lines += [
        f"I make this request under Article 17(1) of {law}, and {objections}."
        + (" After an objection you may go on only if you show compelling legitimate grounds that override my interests, rights and freedoms." if reason else ""),
        "",
    ]
    if uk:
        lines += [
            "Please tell everyone you have passed the data to about the erasure, and tell me who they are (Article 19).", "",
            "Please answer without undue delay and within one month (Articles 12(3) and 12A). If you refuse, tell me why and which exception you rely on. I can then complain to you under section 164A of the Data Protection Act 2018, and to the Information Commission (ICO).", "",
        ]
    else:
        lines += [
            "Please tell everyone you have passed the data to about the erasure, and tell me who they are (Article 19). Where you have made the data public, please take reasonable steps to tell others who use it that I have asked for erasure (Article 17(2)).", "",
            "Please answer without undue delay and within one month (Article 12(3)). If you refuse, tell me why within the same month (Article 12(4)), and which exception you rely on. I can then complain to my data protection authority.", "",
        ]
    lines += [
        "Please confirm in writing what you have erased. This email address is one I use only for requests like this. You may ask for more information only if you have reasonable doubts about who I am (Article 12(6)), and then only what is necessary. The details on the page itself should be enough.", "",
        "Regards,", name, date,
    ]
    return "Request to erase personal data", lines


def erasure_sv(name, link, reason, date):
    lines = [
        "Hej,", "",
        "Jag begär att ni raderar mina personuppgifter enligt artikel 17.1 i dataskyddsförordningen (GDPR). Begäran gäller:", "",
        f"- Namn som det visas: {name}",
        f"- Sida: {link}", "",
    ]
    if reason:
        lines += [f"Jag invänder också mot behandlingen enligt artikel 21.1. Skäl: {reason}. Ni får då inte längre behandla uppgifterna om ni inte kan påvisa avgörande berättigade skäl som väger tyngre än mina intressen, rättigheter och friheter.", ""]
    lines += [
        "Om ni använder uppgifterna för direkt marknadsföring invänder jag även mot det, enligt artikel 21.2.", "",
        "Jag ber er också att", "",
        "1. underrätta dem som ni har lämnat ut uppgifterna till om raderingen och tala om för mig vilka de är (artikel 19),",
        "2. bekräfta skriftligen vad som har raderats.", "",
        "Ni ska svara utan onödigt dröjsmål och senast inom en månad (artikel 12.3). Om ni inte gör det jag begär ska ni inom samma tid förklara varför (artikel 12.4). Ange då vilket undantag ni stödjer er på.", "",
        "Den här e-postadressen använder jag bara för sådana här ärenden. Ni får begära ytterligare information bara om ni har rimliga skäl att betvivla min identitet, och då bara det som är nödvändigt (artikel 12.6). Uppgifterna på sidan bör räcka.", "",
        "Om ni inte raderar uppgifterna kan jag lämna in ett klagomål till Integritetsskyddsmyndigheten (IMY).", "",
        "Med vänlig hälsning", name, date,
    ]
    return "Begäran om radering av personuppgifter (artikel 17 GDPR)", lines


def pushback_en(region, name, request_date, asked_for, date):
    law = "the UK GDPR" if region == "uk" else "the GDPR"
    lines = [
        "Hello,", "",
        f"On {request_date} I asked you to erase my personal data. You replied by asking for {asked_for}.", "",
        f"Under Article 12(6) of {law} you may ask for additional information only if you have reasonable doubts about my identity, and only what is necessary to confirm it. You haven't explained any such doubt. I only ask you to remove what your page already shows: I don't ask you to send me anything.", "",
        ("EU and EEA regulators have issued reprimands over similar demands. They don't bind UK companies, but Article 12(6) of the UK GDPR is worded the same way:" if region == "uk" else "Regulators have issued reprimands over similar demands:"), "",
        "- Norway, 16 September 2024, Norwegian Air Shuttle: photo ID requested without showing reasonable doubts (Articles 12(6), 12(2) and 5(1)(c))",
        "- Sweden, 29 October 2025, Klarna Bank: more data requested than necessary to identify the person (Articles 12(6) and 12(2))",
        "- Ireland, 16 December 2020: a copy of a national ID card required for an erasure request (Articles 5(1)(c) and 12(2), among others)", "",
        "Please either act on my request, or tell me what your doubt is and which less intrusive way I can use, such as a link sent to this email address. The one-month time limit still matters to me, and I can complain to the regulator.", "",
        "Regards,", name, date,
    ]
    return "Your request for ID", lines


def pushback_sv(name, request_date, asked_for, date):
    lines = [
        "Hej,", "",
        f"Den {request_date} begärde jag att ni skulle radera mina personuppgifter. Ni svarade med att be om {asked_for}.", "",
        "Enligt artikel 12.6 i dataskyddsförordningen (GDPR) får ni begära ytterligare information bara om ni har rimliga skäl att betvivla min identitet, och bara det som är nödvändigt för att bekräfta den. Ni har inte förklarat något sådant tvivel. Jag ber er bara ta bort det som sidan redan visar, inte att lämna ut något till mig.", "",
        "Tillsynsmyndigheter har utfärdat reprimander för liknande krav:", "",
        "- Sverige, IMY, 29 oktober 2025, Klarna Bank: fler uppgifter begärdes än vad som var nödvändigt (artiklarna 12.6 och 12.2)",
        "- Norge, 16 september 2024, Norwegian Air Shuttle: foto-id begärdes utan att rimliga skäl för tvivel hade visats (artiklarna 12.6, 12.2 och 5.1 c)",
        "- Irland, 16 december 2020: kopia av nationellt id-kort krävdes för en begäran om radering (bland annat artiklarna 5.1 c och 12.2)", "",
        "Gör det jag har begärt, eller förklara vad ert tvivel gäller och vilket mindre ingripande sätt jag kan använda, till exempel en länk till den här e-postadressen. Om ni inte gör det kan jag lämna in ett klagomål till Integritetsskyddsmyndigheten (IMY).", "",
        "Med vänlig hälsning", name, date,
    ]
    return "Er begäran om legitimation", lines


def ccpa_opt_out(name, link, date):
    lines = [
        "Hello,", "",
        "I am a California resident. Under Civil Code section 1798.120(a), I direct you not to sell or share my personal information. It concerns:", "",
        f"- Name as shown: {name}",
        f"- Page: {link}", "",
        "This request does not need a verifiable consumer request (11 CCR 7026(d)), and you may not require me to verify my identity (11 CCR 7060(b)). If you can act without more information, the rules say you must.", "",
        "Please stop as soon as feasibly possible, and within 15 business days at the latest (11 CCR 7026(f)(1)). If you offer a way to confirm that the request has been processed (11 CCR 7026(g)), please tell me how to use it.", "",
        "Regards,", name, date,
    ]
    return "Request to opt out of sale and sharing", lines


def ccpa_delete(name, link, date):
    lines = [
        "Hello,", "",
        "I am a California resident. Under Civil Code section 1798.105, I ask you to delete the personal information you have collected from me, and to notify your service providers, contractors, and the third parties you have sold it to or shared it with, as section 1798.105(c) requires. It concerns:", "",
        f"- Name as shown: {name}",
        f"- Page: {link}", "",
        "Under section 1798.120(a), I also direct you not to sell or share my personal information. This part needs no verification (11 CCR 7026(d)).", "",
        "Please confirm receipt within 10 business days and answer within 45 calendar days (11 CCR 7021). To verify the delete request, please first match it against what you already hold (11 CCR 7060(c)(1)), and avoid asking for more (11 CCR 7060(d)). Verification must be free for me (11 CCR 7060(e)).", "",
        "If you refuse any part, please give the detailed explanation that 11 CCR 7022(f)(1) requires, and delete the rest. If the law doesn't cover this information, please remove the page voluntarily.", "",
        "Regards,", name, date,
    ]
    return "Request to delete personal information", lines


def build(args):
    """Return (result dict, exit code)."""
    region, request, lang = args.region, args.request, args.lang
    if region not in VALID:
        return {"error": f"unknown region '{region}'. Use one of: {', '.join(VALID)}"}, 2
    if request not in VALID[region]:
        return {"error": f"'{request}' is not available for region '{region}'. Use one of: {', '.join(VALID[region])}"}, 2
    if lang == "sv" and region != "se":
        return {"error": "--lang sv is only for region se"}, 2
    date = args.date or dt.date.today().isoformat()
    try:
        dt.date.fromisoformat(date)
    except ValueError:
        return {"error": f"--date must be YYYY-MM-DD, got '{date}'"}, 2

    warnings, notes = [], []
    name = (args.name or "").strip()
    link = (args.listing_url or "").strip()
    reason = (args.reason or "").strip().rstrip(".")
    if not name:
        name = PH_NAME
        warnings.append("No --name given: fill in the name exactly as the listing shows it.")
    if request != "id-pushback":
        if not link:
            link = PH_LINK
            warnings.append("No --listing-url given: add the link to the listing before sending.")
        elif not re.match(r"https?://", link):
            warnings.append("--listing-url does not start with http:// or https://.")
    for field, value in (("name", name), ("reason", reason), ("asked-for", args.asked_for or "")):
        warnings += check_new_data(field, value)
    if request != "id-pushback" and link != PH_LINK:
        # A search link can carry what the user typed. Page ids often look like
        # phone numbers or dates, so only emails and personal numbers are checked here.
        warnings += check_new_data("listing-url", link, PATTERNS[:2])
    if len(reason) > 200:
        warnings.append("--reason is long. Keep it short and not sensitive.")

    if request == "erasure":
        if not reason:
            notes.append("No --reason given: the Article 21(1) objection is left out; the direct-marketing objection stays.")
        if lang == "sv":
            subject, lines = erasure_sv(name, link, reason, date)
        else:
            subject, lines = erasure_en(region, name, link, reason, date)
        if region == "se":
            notes.append("If the site's own page only hides the listing (for example with BankID), send this letter as well, so there is a deletion request on record.")
    elif request == "id-pushback":
        request_date = args.request_date or "[DATE OF YOUR ERASURE REQUEST]"
        asked_for = args.asked_for or "[WHAT THEY ASKED FOR]"
        if not args.request_date or not args.asked_for:
            warnings.append("Give --request-date and --asked-for, or fill in the brackets before sending.")
        if lang == "sv":
            subject, lines = pushback_sv(name, request_date, asked_for, date)
        else:
            subject, lines = pushback_en(region, name, request_date, asked_for, date)
        notes.append("Use only when the site gave no real reason to doubt who you are.")
        if region == "uk":
            notes.append("The rulings cited are EU/EEA decisions. They don't bind UK companies, but UK GDPR Art. 12(6) is worded the same way.")
    elif request == "opt-out":
        subject, lines = ccpa_opt_out(name, link, date)
        notes.append("Try this before the delete letter: it needs no verified identity. Use the site's own 'Do Not Sell or Share' link first if it has one.")
    else:
        subject, lines = ccpa_delete(name, link, date)
        notes.append("The delete right covers only data collected from you (1798.105(a)); publicly available information is outside the law, so the site may refuse. For registered data brokers, use DROP first: https://consumer.drop.privacy.ca.gov")

    key = law_key(region)
    result = {
        "draft_only": True,
        "sent_by": "the user, from their own email or the site's own form",
        "region": region,
        "law": LAW[region],
        "request": request,
        "language": lang,
        "date": date,
        "subject": subject,
        "body": "\n".join(lines),
        "deadline": DEADLINE[(key, request)],
        "sources": SOURCES[key],
        "warnings": warnings,
        "notes": notes + ["Not legal advice. Show the letter to the user; they send it and keep a dated copy."],
    }
    return result, (1 if warnings else 0)


def main():
    p = argparse.ArgumentParser(
        description="Draft a GDPR, UK GDPR or CCPA removal request to a data broker. Draft only: the user sends it.")
    p.add_argument("--region", choices=sorted(VALID), help="eu, se, uk or us-ca")
    p.add_argument("--request", help="erasure or id-pushback (eu, se, uk); opt-out or delete (us-ca)")
    p.add_argument("--name", help="the name exactly as the listing shows it")
    p.add_argument("--listing-url", help="link to the listing")
    p.add_argument("--reason", help="optional short, non-sensitive reason for the Article 21(1) objection")
    p.add_argument("--lang", choices=["en", "sv"], default="en", help="letter language (sv only for region se)")
    p.add_argument("--date", help="date on the letter, YYYY-MM-DD (default: today)")
    p.add_argument("--request-date", help="id-pushback: date of the original erasure request")
    p.add_argument("--asked-for", help="id-pushback: what the site asked for, e.g. 'a copy of my passport'")
    p.add_argument("--sample", action="store_true", help="draft a sample EU erasure letter with made-up details")
    p.add_argument("--output", choices=["text", "json"], default="text", help="output format")
    p.add_argument("--json", action="store_true", help="same as --output json")
    args = p.parse_args()

    if args.sample:
        for k, v in SAMPLE.items():
            if getattr(args, k) is None:
                setattr(args, k, v)
    if not args.region or not args.request:
        p.print_usage(sys.stderr)
        print("error: --region and --request are required (or use --sample)", file=sys.stderr)
        return 2

    result, code = build(args)
    as_json = args.json or args.output == "json"
    if "error" in result:
        if as_json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"error: {result['error']}", file=sys.stderr)
        return code
    if as_json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return code
    print(f"DRAFT ONLY. {result['law']} {result['request']} letter. The user reviews and sends it.\n")
    print(f"Subject: {result['subject']}\n")
    print(result["body"])
    print(f"\nDeadline: {result['deadline']}")
    for w in result["warnings"]:
        print(f"WARNING: {w}")
    for n in result["notes"]:
        print(f"Note: {n}")
    return code


if __name__ == "__main__":
    sys.exit(main())
