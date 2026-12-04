# United Kingdom

Reviewed: 2026-11-30. General information, not legal advice. Each link was opened on the date in its row. If one fails, tell the user and look for the site's current page.

## What's realistic

- Directory sites usually remove a listing on request [likely].
- The data often comes from public records, such as the open register and Companies House. If those stay open, listings can come back.
- You stay on the full electoral register. Company filings stay public, but some details in them can be hidden.

## Rights

| Right | Rule | Source | Last checked |
|---|---|---|---|
| Erasure | In certain cases, such as data no longer needed, unlawful use, or a successful objection. Not absolute: freedom of expression is an exception. | UK GDPR Art. 17, https://www.legislation.gov.uk/eur/2016/679/article/17 | 2026-11-30 |
| Time to answer | One month. It can be extended by two months if you're told why within the first month. The clock starts when the site has any ID information it was entitled to ask for. | Data (Use and Access) Act 2025, s. 76, https://www.legislation.gov.uk/ukpga/2025/18/section/76 | 2026-12-04 |
| ID | Extra information only with "reasonable doubts" about who is asking | UK GDPR Art. 12(6), https://www.legislation.gov.uk/eur/2016/679/article/12 | 2026-11-30 |
| Complain to the company | It must make complaining easy, confirm receipt within 30 days and tell you the outcome. In force since 19 June 2026. | Data Protection Act 2018, s. 164A, https://www.legislation.gov.uk/ukpga/2018/12/section/164A | 2026-12-04 |

The rule that pauses the clock while a company asks what you mean covers access requests only, not erasure.

## Sites

| Site | How it works | How it checks identity | Removal link | Last checked |
|---|---|---|---|---|
| 192.com | Form with name, postcode and email. For yourself or immediate family. Usually done within 24 hours. | A sum to prove you're human, then a link by email. Nothing happens until the user clicks it. | https://www.192.com/c01/new-request/ | 2026-11-30 |
| UKPhonebook | Removal form [likely]. Covers its own sites only. Some people report that listings came back. | Unknown | https://www.ukphonebook.com/remove-me | 2026-12-01 |
| 1stdirectory | Send an erasure request. No removal page found. | Unknown | https://www.1stdirectory.co.uk/ (home page) | 2026-12-01 |

## Fix the source

| Record | What to do | Cost | Link | Last checked |
|---|---|---|---|---|
| Open register | Opt out through the register-to-vote service or the local electoral office. The right to vote isn't affected, and the full register still lists you. | Not stated | https://www.gov.uk/electoral-register/opt-out-of-the-open-register | 2026-11-30 |
| Companies House: home address, signature, occupation, day of birth | Form SR01, sent by post. Each document counts separately. | £34 per document | https://www.gov.uk/guidance/removing-your-home-address-from-the-companies-house-register | 2026-11-30 |
| How to fill in SR01 | If the address is the company's current registered office, change that first | | https://www.gov.uk/government/publications/apply-to-remove-your-personal-details-from-the-companies-house-register-sr01/how-to-complete-the-form-sr01 | 2026-11-30 |

Companies House is a paid form: the user decides, fills it in and pays. For past officers, part of the postcode stays visible.

## Letters

Draft them with `scripts/request_letter.py --region uk --request erasure` and, if a site asks for ID without a good reason, `--request id-pushback`. The user sends them.

## If a site refuses

1. Complain to the company.
2. If that doesn't help, complain to the regulator. The ICO became the Information Commission on 30 September 2026 and still uses the name ICO.

| Where | Link | Last checked |
|---|---|---|
| Steps on GOV.UK | https://www.gov.uk/data-protection/make-a-complaint | 2026-11-30 |
| ICO complaint page | https://ico.org.uk/make-a-complaint/data-protection-complaints/ | 2026-12-01 |
