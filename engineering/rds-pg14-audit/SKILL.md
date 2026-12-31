---
name: "rds-pg14-audit"
description: "Use when the user asks what Amazon RDS or Aurora PostgreSQL 14 will cost after standard support ends on 28 February 2027, which databases will be charged for RDS Extended Support, or whether to pay or upgrade. Covers a read-only inventory from Terraform, CDK, CloudFormation or describe-db-instances JSON, and the surcharge per instance from regional AWS rates."
---

# RDS PostgreSQL 14 Audit

## Overview

Find every PostgreSQL 14 database on RDS and Aurora, price the Extended Support surcharge that starts
on 1 March 2027, and say which databases to upgrade first. The audit is read-only. It works from
infrastructure code alone, so AWS credentials are optional.

Extended Support is on by default. A database that nobody touches keeps running and starts to cost
more, with no outage to warn anyone.

## Key Dates

These are the same for RDS for PostgreSQL and Aurora PostgreSQL.

| Major | Standard support ends | Charges start | Year 3 rate starts | Extended Support ends |
|---|---|---|---|---|
| 12 | 28 Feb 2025 | 1 Mar 2025 | 1 Mar 2027 | 29 Feb 2028 |
| 13 | 28 Feb 2026 | 1 Mar 2026 | 1 Mar 2028 | 28 Feb 2029 |
| **14** | **28 Feb 2027** | **1 Mar 2027** | **1 Mar 2029** | **28 Feb 2030** |
| 15 | 29 Feb 2028 | 1 Mar 2028 | 1 Mar 2030 | 28 Feb 2031 |

PostgreSQL 12 moves to its year 3 rate on the same day that PostgreSQL 14 charges start.

## Rates

USD per hour, from the AWS Price List API on 16 December 2026. The script holds all 36 regions.

| Region | vCPU, years 1-2 | vCPU, year 3 | Serverless v2 ACU, years 1-2 | Serverless v2 ACU, year 3 |
|---|---|---|---|---|
| us-east-1, us-east-2, us-west-2 | 0.100 | 0.200 | 0.085 | 0.170 |
| eu-west-1 | 0.112 | 0.224 | 0.095 | 0.190 |
| eu-west-2 | 0.118 | 0.235 | 0.100 | 0.200 |
| eu-central-1 | 0.122 | 0.244 | 0.104 | 0.207 |
| ap-southeast-1, ap-northeast-1 | 0.120 | 0.240 | 0.102 | 0.204 |
| sa-east-1 | 0.210 | 0.419 | 0.178 | 0.356 |

In almost every region AWS has not yet published a vCPU rate for PostgreSQL 14. The vCPU columns are
the rates AWS charges for PostgreSQL 11 to 13, so call the result an estimate.

## What Gets Billed

| Deployment | Billable vCPUs |
|---|---|
| Single-AZ instance | 1x the instance vCPUs |
| Multi-AZ instance with one standby | 2x, the standby is charged too |
| Read replica | 1x for each replica, 2x if the replica is Multi-AZ |
| Multi-AZ DB cluster (`engine = postgres` on a cluster) | 3x, one writer and two readable standbys |
| Aurora provisioned | 1x for each cluster instance, writer and readers |
| Aurora Serverless v2 | ACU-hours used, so it needs usage data |

Snapshots are not charged, but a database restored from a PostgreSQL 14 snapshot after the cutoff is.

## Workflow

### 1. Build the inventory

**From infrastructure code.** Search for the engine, then read each match:

```bash
grep -rnE "aws_db_instance|aws_rds_cluster|AWS::RDS::DB|DatabaseInstance|DatabaseCluster|engine_version|EngineVersion|VER_14" \
  --include="*.tf" --include="*.tfvars" --include="*.ts" --include="*.py" \
  --include="*.yml" --include="*.yaml" --include="*.json" .
```

Resolve variables and module inputs to real values. Write one row per database instance:

```json
[
  {"DBInstanceIdentifier": "orders-prod", "Engine": "postgres", "EngineVersion": "14.10",
   "DBInstanceClass": "db.r6g.xlarge", "MultiAZ": true, "AvailabilityZone": "eu-west-1a"}
]
```

Write one row for each Aurora instance, and three rows for a Multi-AZ DB cluster. Add
`DBClusterIdentifier` to those rows so that they are not doubled. The script warns when a Multi-AZ
DB cluster has fewer than three rows, or when `MultiAZ` is not `true` or `false`. If a value
cannot be resolved, leave the key out and the script lists the row as not priced.

**From a live account.** Ask first, then run this once per region:

```bash
aws rds describe-db-instances --region eu-west-1 --output json > rds-eu-west-1.json
```

Keep the file out of git, because it contains endpoints and account details. Code shows what was
declared and the account shows what is running. If you have both, trust the account.

### 2. Price it

```bash
python3 scripts/pg14_surcharge.py rds-eu-west-1.json
python3 scripts/pg14_surcharge.py rds-eu-west-1.json --json
python3 scripts/pg14_surcharge.py inventory.json --region eu-west-1
python3 scripts/pg14_surcharge.py --sample
```

Exit code `0` means no PostgreSQL 14, `1` means PostgreSQL 14 was found, `2` means bad input. Code `1`
is a normal audit result.

Keep Serverless v2 out of the headline total, even when the user wants one number. Scaling limits are
not usage, so a total built on the maximum capacity is a worst case and not an estimate. Give the
provisioned total, name the serverless clusters it leaves out, quote their ACU rate, and ask for the
average of the CloudWatch metric `ServerlessDatabaseCapacity`.

A year is 8,760 hours here. The first year of charges contains 29 February 2028, which adds 0.3%.

Check one row by hand: a Multi-AZ `db.r6g.xlarge` in us-east-1 is 4 vCPUs x 2 x 0.100 x 730 hours, so
584.00 a month.

### 3. Check the enrollment setting

Read `EngineLifecycleSupport` on each instance. For Aurora and Multi-AZ DB clusters, read it on the
cluster with `aws rds describe-db-clusters`.

- `open-source-rds-extended-support` (the default): no downtime, and the surcharge applies.
- `open-source-rds-extended-support-disabled`: AWS schedules a major version upgrade, with downtime,
  after standard support ends. If that upgrade fails, AWS enrolls the database and charges for it.

### 4. Recommend

Default to upgrading before 28 February 2027, and rank the databases by annual surcharge.

1. Target PostgreSQL 16 or 17. Version 15 leaves standard support on 29 February 2028, which means
   doing the same work again a year later.
2. List the versions each database can move to before naming a target. Pass the version it runs now,
   and `--engine aurora-postgresql` for Aurora:

   ```bash
   aws rds describe-db-engine-versions --engine postgres --engine-version 14.10 \
     --query "DBEngineVersions[].ValidUpgradeTarget[].EngineVersion"
   ```

3. Delete idle databases and unused replicas first. That removes the surcharge with no upgrade.
4. Paying is reasonable when a database will be retired within months. Write down the end date, an
   owner and the monthly cost.

## Proactive Triggers

Raise these without being asked:

- **PostgreSQL 14 in infrastructure code** -> give the 1 March 2027 start date and offer to price it.
- **Multi-AZ left out of an estimate** -> the standby is charged too, so the real figure is double.
- **PostgreSQL 15 proposed as the target** -> its own charges start on 1 March 2028. Suggest 16 or 17.
- **Extended Support disabled on a production database** -> AWS will schedule a major upgrade with
  downtime. Plan the upgrade before AWS does.
- **PostgreSQL 12 or 13 in the same account** -> it is being charged today, so it goes first.

## Output Artifacts

| When you ask for... | You get... |
|---|---|
| "What will PG14 cost us?" | Monthly, annual and three-year totals in USD, with the rate date |
| "Which databases are exposed?" | Table by annual cost: instance, version, class, region, billable vCPUs |
| "Scan our Terraform" | The same table with file and line for each database, plus unresolved values |
| "Should we pay or upgrade?" | One recommendation per database with its reason and a deadline |
| "Something for finance" | Short summary: total, start date, what is left out, decision needed |

Always list the databases the script did not price. A total that hides them reads as complete.

## Anti-Patterns

| Do not | Do this instead |
|---|---|
| Multiply by instance count | Multiply by billable vCPUs, with standbys and replicas included |
| Use us-east-1 rates everywhere | Use the rate for the region, sa-east-1 is more than twice as high |
| Present the total as an exact bill | Call it an estimate and give the date of the rates |
| Assume reserved pricing lowers the surcharge | Treat it as a separate charge until a bill shows otherwise |
| Disable Extended Support to save money | Upgrade on your own schedule, disabling it hands AWS the timing |
| Guess a vCPU count or an ACU average | List the database as not priced and say what is missing |
| Run `modify-db-instance` during the audit | Report only, and leave changes to a reviewed upgrade plan |

## Related Skills

- **cloud-finops**: Use when the question is the whole cloud bill, commitments or cost anomalies. Not
  for a surcharge that has not been billed yet.
- **migration-architect**: Use when the upgrade is agreed and needs phases, validation and rollback.
  Not for finding or pricing databases.
- **terraform-patterns**: Use when the Terraform modules themselves need a review. Not for support
  dates or cost.
- **aws-solution-architect**: Use when designing a new AWS architecture. Not for auditing databases
  that already run.

## Cross-References

- Cloud bill analysis: [cloud-finops](../cloud-finops/skills/cloud-finops/SKILL.md)
- Upgrade planning: [migration-architect](../skills/migration-architect/SKILL.md)
- Terraform review: [terraform-patterns](../terraform-patterns/skills/terraform-patterns/SKILL.md)
- AWS design: [aws-solution-architect](../../engineering-team/skills/aws-solution-architect/SKILL.md)
- Dates: "Release calendar for Amazon RDS for PostgreSQL" and its Aurora counterpart in the AWS docs
- Rates: AWS Price List API, `AmazonRDS` offer, usage types that contain `ExtendedSupport`
