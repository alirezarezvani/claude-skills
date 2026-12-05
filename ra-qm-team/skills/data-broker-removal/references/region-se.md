# Sweden

Reviewed: 2026-11-30. General information, not legal advice. Read [region-eu.md](region-eu.md) too. Each link was opened on the date in its row. If one fails, tell the user and look for the site's current page.

## What's realistic

- Ask every site for deletion (GDPR Art. 17). Hiding the listing with BankID is quicker and can be done while you wait, but it isn't deletion. If deletion is refused, complain to IMY, the Swedish data protection agency.
- Deletion isn't guaranteed. Many of these sites have a publishing certificate (utgivningsbevis), which gives them constitutional protection similar to newspapers.
- The law is moving. Check the news before you state what the sites must do.

## What changed in November 2026

Everything in this table is [likely]: IMY's pages were read through a summary and compared with news reports.

| Site | IMY decision, 3 November 2026 |
|---|---|
| MrKoll, Upplysning | Reprimanded for how they handled deletion requests (GDPR Art. 17) |
| Lexbase, Krimfup | Reprimanded, and ordered to stop crime data being searchable by name, personal number or address. They have two months once the decisions are final. |
| Ratsit, Merinfo, Hitta, Eniro and others | Not covered |

No fines. The decisions can be appealed, and the outcome isn't known. A law change that limits these sites is expected in 2027 at the earliest [likely: SVT, November 2024].

| Source | Link | Last checked |
|---|---|---|
| IMY news | https://www.imy.se/nyheter/soktjanster-behandlar-personuppgifter-pa-otillatet-satt/ | 2026-11-30 |
| IMY, what private people can do | https://www.imy.se/privatperson/dataskydd/imys-granskningar-av-soktjanster-ar-avslutade/ | 2026-11-30 |
| IMY, sites with a publishing certificate | https://www.imy.se/privatperson/dataskydd/vi-guidar-dig/utgivningsbevis/ | 2026-11-30 |

## Sites

BankID is always used by the user, on their own device. Signing in with BankID shows the site the user's personal number [likely].

| Site | How it works | How it checks identity | Removal link | Last checked |
|---|---|---|---|---|
| Ratsit | Sign in with BankID to remove yourself. Can take up to 24 hours. The page warns that companies, such as delivery and credit-check firms, then can't look you up. | BankID | https://www.ratsit.se/tabort | 2026-12-03 |
| Hitta | Search for your listing and click "Ta bort" | Not stated | https://www.hitta.se/kontakta-oss/ta-bort-kontaktsida | 2026-11-30 |
| Birthday.se | Email the site. It says it then deletes your data from its public search and its own systems. It publishes under a publishing certificate. | Not stated | Email info@birthday.se, as its page https://www.birthday.se/personuppgifter says | 2026-12-03 |
| Merinfo | Removal page. Reported to hide rather than delete [likely]. | BankID [likely] | https://www.merinfo.se/ta-bort-mina-uppgifter | 2026-12-01 |
| MrKoll | Choose full deletion if offered [likely]. MrKoll told SVT that contacting them is enough. | BankID [likely] | https://mrkoll.se/om/ta-bort | 2026-12-01 |
| Eniro | Update page | BankID [likely] | https://uppdatera.eniro.se/person | 2026-12-01 |
| Upplysning | Public search paused in August 2026 [likely]. Check if it's back. | Unknown | No link found | |
| Lexbase, Krimfup | Court cases. Ask for deletion by letter. | Unknown | No link found | |

If the site's page only hides, have the user send the Swedish erasure letter as well (`scripts/request_letter.py --region se --request erasure --lang sv`), so that the user has a deletion request to point to.

## Stop new copies

| What | How | Link | Last checked |
|---|---|---|---|
| SPAR ad block (reklamspärr) | Sign in to the e-service. Stays until removed. Covers only addressed ads that use SPAR. Can take about three months. | https://www.statenspersonadressregister.se/master/start/personuppgifter/reklamspaerr/ | 2026-11-30 |
| NIX-Telefon | Blocks sales calls, also to mobile phones. By web, phone or letter. Stays until lifted. Can take two months. | https://nixtelefon.org/hantera-din-sparr/jag-vill-sparra-mitt-telefonnummer | 2026-11-30 |
| NIX-Adresserat | Blocks addressed ad mail. Sign in with BankID [likely]. | No consumer link found | |

Skatteverket doesn't remove data from other websites, and can't stop data it has already handed out: https://www.skatteverket.se/privat/etjansterochblanketter/svarpavanligafragor/flyttfolkbokforing/faqfolkbokforing/kanjagfabortpubliceradepersonuppgifterpamig.5.46ae6b26141980f1e2d1b22.html (last checked 2026-11-30).

If the user has a threat against them, protected personal data (skyddade personuppgifter) is a separate route through Skatteverket [likely]. Stop and see the high-risk row in [safety-stops.md](safety-stops.md).

## If a site refuses

1. Ask the site first and keep proof. It should answer within one month.
2. Then complain to IMY. For deletion, show that you asked and waited a month.

| Where | Link | Last checked |
|---|---|---|
| IMY complaint | https://www.imy.se/privatperson/utfora-arenden/lamna-ett-klagomal/ | 2026-11-30 |

Tell the user before they complain: the complaint becomes a public document, and the site can read it. Someone with protected personal data should send it by letter. [likely]
