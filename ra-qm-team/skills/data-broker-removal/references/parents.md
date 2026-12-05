# Parent companies: one request, many sites

Reviewed: 2026-11-30. Ownership and coverage change. Each link was opened on the date in its row. If one fails, tell the user and look for the site's current page.

## How to use this

1. Before going site by site, check if a found site is in the first table.
2. Put the parent request above its sites in the report, and name the sites it should clear.
3. After the request, check every site it should have cleared. Never assume it worked.
4. If a site is still listed, use its own opt-out.

California residents: start with DROP in [region-us.md](region-us.md). It reaches registered data brokers in one request, through the state's own system.

## One request covers several sites

| Parent | Sites covered | Not covered | Link | Last checked |
|---|---|---|---|---|
| PeopleConnect | TruthFinder, Intelius, Instant Checkmate, US Search [likely] | Zabasearch, Classmates, and data from a paid account [likely] | https://suppression.peopleconnect.us/login | 2026-12-01 |
| Whitepages | Whitepages, 411.com [likely] | 411.info and Contacts411 [likely] | https://www.whitepages.com/suppression_requests | 2026-12-01 |

### PeopleConnect: read before you start

This request asks for more than most listings show. Everything here is [likely]: it comes from removal guides.

| Point | What to expect | What to do |
|---|---|---|
| Who | Requests sent by a helper or a removal service are refused | The user does it |
| Email | A link that must be clicked within 15 minutes | Use the separate opt-out email. The user clicks the link. |
| Details | Legal name, birth date and full street address | This is new data for the site. Stop, show the list, and let the user decide. Don't type it for them. |
| Code | Sent to a phone or email that the user picks | The user enters it. Pick email if the listing doesn't show the phone number. |
| Result | The listing is hidden ("Suppressed"), not deleted | Say so in the report |

If the user doesn't want to share that much:

- California: use DROP instead, or draft the opt-out letter with `scripts/request_letter.py --region us-ca --request opt-out`. That request needs no verified identity.
- Elsewhere: leave it, and note "asks for birth date and address" in the report.

## Same owner, but don't rely on one request

| Owner | Sites | Why separate requests | Status |
|---|---|---|---|
| The Lifetime Value Co. | BeenVerified, PeopleLooker, and reportedly PeopleSmart, NeighborWho, Ownerly, NumberGuru and Bumper | Guides disagree. Some say one BeenVerified opt-out covers the others, some say each brand keeps its own list. | PeopleLooker's owner is confirmed on its own privacy page, https://www.peoplelooker.com/privacy/ (last checked 2026-11-30). The rest is [likely]. |

Send BeenVerified first. Then check the others, and send a request to each one that still shows a listing.

## No shared route found

| Country | Sites | Run by | Source, last checked |
|---|---|---|---|
| Sweden | MrKoll | Nusvar AB | News report, https://www.aka.se/imy-beslut-soktjanster/ (2026-11-30) |
| Sweden | Upplysning | Upplysning Checknode AB | Same |
| Sweden | Lexbase | Legal Newsdesk Sweden AB | Same |
| Sweden | Krimfup | Fuplex AB | Same |
| UK | UKPhonebook | Simunix Ltd. Its form covers only its own sites [likely]. | https://www.optery.com/data-brokers/simunix-ltd (2026-11-30) |

These are four separate Swedish companies in the report. Whether any share an owner wasn't found. Send one request per site.

## Adding a parent company

Add a row only if the company's own page, or two independent sources, say that one request covers several sites. Give the link and the date. If sources disagree, use the second table.
