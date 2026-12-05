# data-broker-removal

Helps a person find their own listings on data broker and people-search sites and get them removed or hidden, under the rules where they live: the US with California (CCPA, DROP), the UK (UK GDPR), the EU/EEA (GDPR) and Sweden.

Draft only: the skill reports what it finds and drafts each request. The person fills in every form and sends every request. Not legal advice.

## Usage

Ask, for example: "How do I get my address off Spokeo?", "Ratsit and MrKoll list me, how do I get deleted?" or "This site wants my passport before it removes me."

## Scripts

```bash
# Draft a letter (GDPR, UK GDPR or CCPA). Exit 1 = fix a warning first.
python3 scripts/request_letter.py --sample
python3 scripts/request_letter.py --region uk --request erasure --name "Name as shown" --listing-url "https://site.example/listing"
python3 scripts/request_letter.py --region us-ca --request opt-out --name "Name as shown" --listing-url "https://site.example/listing" --output json

# Track sent requests against their legal deadlines. Exit 1 = something is due.
python3 scripts/followup_log.py --template > requests.csv
python3 scripts/followup_log.py --log assets/requests.example.csv --as-of 2026-12-03
```

Both are standard-library Python 3 with no network calls. Exit codes: 0 fine, 1 warnings or action due, 2 invalid input.

## Layout

| Path | Contents |
|---|---|
| `SKILL.md` | Workflow, hard rules, anti-patterns |
| `references/` | Region files, parent companies, safety stops, report and request detail, anti-patterns, final tips |
| `scripts/` | Letter generator and follow-up log |
| `assets/requests.example.csv` | A sample request log |
| `evals/evals.json` | Three behaviour cases |
