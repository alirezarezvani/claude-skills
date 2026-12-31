# RDS PostgreSQL 14 Audit

Finds PostgreSQL 14 databases on Amazon RDS and Aurora, and estimates the Extended Support surcharge
that starts on 1 March 2027. Read-only, and it works from infrastructure code without AWS credentials.

## Use

```bash
python3 scripts/pg14_surcharge.py --sample
python3 scripts/pg14_surcharge.py rds.json --json
```

`rds.json` is the output of `aws rds describe-db-instances --output json`, or a list of rows with the
same keys. The script uses only the Python standard library and makes no network calls.

Exit codes: `0` nothing to act on, `1` a PostgreSQL 14 database was found (priced, not priced or facing a forced upgrade), `2` bad input. Rows with no engine version are listed as CHECK VERSION and do not change the exit code.

## Limits

- Compute surcharge only. Serverless v2 is listed with its ACU rate but is not in the total.
- Rates are from the AWS Price List API on 16 December 2026; most regions had no PostgreSQL 14 vCPU rate yet, so the PostgreSQL 11-13 rates stand in. The script prints this note with every report. Check them again before setting a budget.

The workflow, dates and billing rules are in [SKILL.md](SKILL.md).
