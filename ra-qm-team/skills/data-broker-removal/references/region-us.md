# United States (with California)

Reviewed: 2026-11-30. General information, not legal advice. Each link was opened on the date in its row. If one fails, tell the user and look for the site's current page.

## What's realistic

- Most people-search sites have a free opt-out, one site at a time. It stops the site showing or selling the listing. It doesn't delete the public record behind it.
- Listings can come back when public records change. Relatives' listings may still name the user.
- California residents have the strongest tools. Elsewhere it depends on the state.

## Do first

| Who | What | Link | Last checked |
|---|---|---|---|
| California residents | DROP: one deletion request to all registered data brokers | https://consumer.drop.privacy.ca.gov | 2026-12-01 |
| California residents | DROP, how it works | https://privacy.ca.gov/drop/how-drop-works/ | 2026-11-30 |
| Everyone | Parent companies: [parents.md](parents.md) | | |
| Everyone | Browser privacy signal: [final-tips.md](final-tips.md) | | |

## California rights

| Right | Rule | Section |
|---|---|---|
| "Don't sell or share my data" | No verified identity needed. The site may ask only for what it needs to find the data, and must not make it a burden, such as a photo of you with your license. | 7026(d), 7060(b) |
| Time to stop selling or sharing | As soon as feasible, at most 15 business days | 7026(f)(1) |
| Proof | The site may offer a way to confirm that the opt-out was processed (optional, not a duty) | 7026(g) |
| Browser signal | A business that sells or shares data must treat it as an opt-out and show whether it processed it | 7025 |
| Delete (data the business collected from you) | Confirm within 10 business days, answer within 45 calendar days, up to 90 in total with notice. A refusal needs a detailed explanation. | 7021, 7022(f); Civil Code 1798.105 |
| Verifying a delete request | The site must try what it already holds first. Verification must be free. No notarized papers unless the site pays for them. | 7060(c) to (e) |
| A helper acting for you | The site may ask for your signed permission, and may ask you to confirm it or verify who you are | 7063(a) |

Source: CCPA regulations, current official text (effective 29 October 2026), https://cppa.ca.gov/regulations/pdf/ccpa_regs_coic.pdf. The sections cited here and in `scripts/request_letter.py` (7021, 7022(f)(1), 7026(d), (f) and (g), 7060(b) to (e)) were last checked against it on 2026-12-04.

**Limits.** Only California residents have these rights, and only larger or data-selling businesses are covered. Publicly available information, such as property records, is outside the law, and the delete right covers only data collected from the user. So a site can refuse to delete a listing built on other sources. DROP and the opt-out work better for people-search sites. Law: CCPA statute, https://cppa.ca.gov/pdf/20260101_ccpa_statute.pdf (last checked 2026-11-30).

### About DROP

| Point | Detail |
|---|---|
| Who | California residents. The user fills it in. The state checks residency, and the user chooses how much to enter. |
| Reach | Registered data brokers only: "over 600" on the DROP page |
| Timing | Brokers have processed requests since August 2026 and must check at least every 45 days. A status can take up to 90 days. |
| What brokers may keep | Data the user gave them directly, publicly available data, data exempt by law |

DROP asks for details that count as new data. Explain that it's the state's own system, and let the user decide.

## Other states

Many other states have privacy laws with rights to delete and to opt out of sale. The list changes often, so don't state from memory which rights apply. Look up the state attorney general's privacy page during the run and cite it. If you can't find one, use the sites' own opt-outs, which are open to everyone.

## Sites

Facts in this table marked [likely] come from removal guides, not from the site.

| Site | How it works | How it checks identity | Removal link | Last checked |
|---|---|---|---|---|
| Intelius, TruthFinder, Instant Checkmate, US Search | See [parents.md](parents.md) | | | |
| Spokeo | Link to the listing plus an email [likely] | Email link [likely] | https://www.spokeo.com/optout | 2026-12-01 |
| Whitepages | Link to the listing [likely] | Automated phone call with a code [likely] | https://www.whitepages.com/suppression_requests | 2026-12-01 |
| Radaris | Link to each listing [likely]. Listings are often reported to come back. | Email link [likely] | https://radaris.com/control/privacy | 2026-12-01 |
| USPhoneBook | Opt-out form | Unknown | No link: find the opt-out page on the site | 2026-12-01: blocked a visitor from outside the US [likely] |
| ThatsThem | Opt-out form | Unknown | https://thatsthem.com/optout | 2026-12-01 |
| FamilyTreeNow | Search for the listing and remove it [likely] | Unknown | No link: find the opt-out page on the site | 2026-12-01: blocked a visitor from outside the US [likely] |
| BeenVerified | Search for the listing. One opt-out per email address [likely]. | Email link [likely] | https://www.beenverified.com/app/optout/search | 2026-12-01 |

Some US sites block visitors from outside the US [likely]. If a page is blocked, tell the user and don't try to get around it.

A phone code means giving the site a working phone number. If the listing doesn't already show that number, it's new data: stop and ask.

For more sites, see the Big Ass Data Broker Opt-Out List, https://github.com/yaelwrites/Big-Ass-Data-Broker-Opt-Out-List (last checked 2026-11-30). Link to it. Don't copy from it, because its license doesn't allow commercial use.

## Letters

California: draft them with `scripts/request_letter.py --region us-ca --request opt-out` (try first: no verified identity needed) or `--request delete`. The user sends them.

## If a site refuses

| Where | Who it's for | Link | Last checked |
|---|---|---|---|
| CalPrivacy complaint form | California residents | https://cppa.ca.gov/webapplications/complaint | 2026-11-30 |
| California Attorney General, CCPA page | California residents | https://oag.ca.gov/privacy/ccpa | 2026-11-30 |
| FTC advice on people-search sites | Everyone | https://consumer.ftc.gov/articles/what-know-about-people-search-sites-sell-your-information | 2026-11-30 |
