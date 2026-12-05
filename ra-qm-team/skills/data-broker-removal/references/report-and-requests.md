# Report, requests and follow-up

Detail for Steps 6 to 8 of the workflow in `SKILL.md`.

## Step 6: the report

| Site | What it shows | Removal link | How it checks identity | Effort | Notes |
|---|---|---|---|---|---|

- **What it shows:** kinds of detail plus match, e.g. "name (matches), street address (not shared by you), relatives".
- **How it checks identity:** nothing, email link, phone code, BankID, ID document, or unknown.
- **Effort:** Low (form plus email link), Medium (code, BankID, several steps), High (letter, ID or fee).
- **Notes:** parent company, "hide only", "new source", "couldn't check", and the link's last-checked date.

Sort by exposure, then effort. Put a parent-company request above the sites it clears. Below the table: what you couldn't check and why, the public record the data seems to come from, and what to do first, following the region file. If it says to ask for deletion, include the deletion request even when hiding is quicker.

## Step 7: drafting the requests

For each site the user picks, one at a time:

1. **Site's own form:** give the link, numbered steps and the exact details to enter, all from the listing. Name any field that is new data for the site; the user decides.
2. **Letter:** generate it with `scripts/request_letter.py` and show it. The user sends it from their own email and keeps a dated copy.
3. **Proving who you are:** suggest the least intrusive route first.

| Order | Route |
|---|---|
| 1 | California: "Don't sell or share" (`--request opt-out`). It needs no verified identity. |
| 2 | Link to the listing, plus the separate opt-out email |
| 3 | Confirm details the listing already shows |
| 4 | A code or BankID, done by the user |
| 5 | EU and UK: the ID pushback letter (`--request id-pushback`) if the site gives no real reason to doubt who the user is |
| 6 | ID as a last resort, sent by the user, with the ID number, photo and everything not needed covered |

```bash
python3 scripts/request_letter.py --region us-ca --request opt-out --name "Name as shown" --listing-url "https://site.example/x"
python3 scripts/request_letter.py --region uk --request id-pushback --request-date 2026-11-02 --asked-for "a copy of my passport" --name "Name as shown"
```

Exit 1 means the letter has a warning to fix first, for example a detail that looks like a phone or ID number the listing may not show.

## Step 8: the follow-up log

Keep one row per request the user has sent, in a file outside git (`python3 scripts/followup_log.py --template` prints the header). Use the site name, never the listing link.

```bash
python3 scripts/followup_log.py --log requests.csv          # today's view
python3 scripts/followup_log.py --log requests.csv --json   # for another tool
```

It gives each request its legal deadline (GDPR and UK GDPR one month, CCPA opt-out 15 business days, CCPA delete 45 days, otherwise a 45-day check-in) and the next step: wait, reminder, or complaint to IMY, the ICO, CalPrivacy or the national data protection authority. Exit 1 means something is overdue, refused or due within a week; each row's `state` in `--json` says which. A CCPA delete request still "waiting" after the 10-business-day receipt deadline shows as `check`. Offer to re-check on the due date; don't set up schedules unasked.

## Output artifacts

| Request | Output |
|---|---|
| "Find where I'm listed" | Report table: site, what it shows (masked), removal link, identity check, effort, notes |
| "Get me off these sites" | Per-site steps for the site's own form, with only the details the listing shows |
| "Write the removal letter" | A GDPR, UK GDPR or CCPA letter from `request_letter.py`, ready for the user to send |
| "They want my ID" | An Article 12(6) pushback letter citing regulator rulings |
| "Did they answer in time?" | Follow-up log with deadlines, days left and the complaint route |
| "What else can I do?" | Final tips: opt-out email, privacy signal, breach check, fixing the public source |
