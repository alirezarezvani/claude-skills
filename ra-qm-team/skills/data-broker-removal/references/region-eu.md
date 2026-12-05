# European Union and EEA

Reviewed: 2026-11-30. General information, not legal advice. Use this with the country file if there is one (Sweden: [region-se.md](region-se.md)).

## What's realistic

- The same law (GDPR) applies in every EU and EEA country, but national rules on free speech and public records differ a lot.
- Ask for erasure and object at the same time. A site may refuse by pointing to freedom of expression or a legal duty.
- This file has no site list. Find sites by searching, and mark each one "new source".

## Rights

| Right | Rule | Article |
|---|---|---|
| Erasure | Among others: the data is no longer needed, the use is unlawful, or the user objects and the site has no overriding reason | 17(1) |
| Exception | Freedom of expression and information | 17(3)(a) |
| Object | At any time, for reasons to do with the user's own situation. The site must stop unless it shows compelling grounds. | 21(1) |
| Object to direct marketing | Always. The site must stop. | 21(2) and (3) |
| Time to answer | One month. It can be extended by two months if you're told within the first month. | 12(3) |
| Refusal | The site must tell you that you can complain to a regulator | 12(4) |
| ID | Extra information only with "reasonable doubts" about who is asking | 12(6) |

Text read on a third-party copy, https://gdpr-info.eu/ (articles 12, 17 and 21, last checked 2026-11-30). The official EUR-Lex page didn't load for the checker.

## Rulings on ID demands

Use these in the pushback letter.

| Regulator | Date | What happened | Link | Last checked |
|---|---|---|---|---|
| Norway | 16 Sep 2024 | Norwegian Air Shuttle reprimanded for asking for photo ID without showing reasonable doubt | https://edpb.europa.eu/system/files/2025-02/nosa-2024-09-decisionpublic.PDF | 2026-12-04 |
| Sweden (IMY) | 29 Oct 2025 | Klarna Bank reprimanded for asking for more data than needed to identify the person | https://www.edpb.europa.eu/system/files/2026-07/decision-no-3682.pdf | 2026-12-04 |
| Ireland | 16 Dec 2020 | Reprimand for requiring a copy of a national ID card for an erasure request | https://www.edpb.europa.eu/system/files/2021-10/ie_2020-12_summarypublic.pdf | 2026-12-04 |

The first two were about access requests. The ID rule in Article 12(6) covers erasure requests too.

## How to ask

1. Look in the site's privacy policy for the company name, the contact and the data protection officer.
2. Use the site's own form if it has one. Otherwise send the letter.
3. Note the date. If there's no answer in one month, send one reminder, then complain.

## Letters

Draft them with `scripts/request_letter.py --region eu --request erasure` and, if a site asks for ID without a good reason, `--request id-pushback`. The user sends them.

## If a site refuses

Complain to the data protection authority where the user lives. The user can also go to court.

| Where | Link | Last checked |
|---|---|---|
| All national authorities (EU, Iceland, Liechtenstein, Norway) | https://www.edpb.europa.eu/about-edpb/about-edpb/members_en | 2026-11-30 |
| Your rights, European Commission | https://commission.europa.eu/law/law-topic/data-protection/information-individuals_en | 2026-11-30 |
