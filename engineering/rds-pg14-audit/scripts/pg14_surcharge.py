#!/usr/bin/env python3
"""Price the RDS Extended Support surcharge for PostgreSQL 14 instances.

Reads `aws rds describe-db-instances --output json` (a file, or "-" for stdin) or a
hand-written list of rows with the same keys. Makes no network or AWS calls.

Exit codes: 0 nothing to act on, 1 a PostgreSQL 14 database was found (priced, not priced
or facing a forced upgrade), 2 bad input. Older majors and rows with no engine
version (CHECK VERSION) are listed but do not change the exit code.
"""
import argparse
import json
import re
import sys

# USD per hour: (vCPU years 1-2, vCPU year 3, ACU years 1-2, ACU year 3).
# AWS Price List API, AmazonRDS offer, checked 2026-12-16. Except in ap-southeast-6, AWS had
# not published a PostgreSQL 14 vCPU rate yet, so the vCPU columns are the PostgreSQL 11-13 rates.
RATES = {
    "us-east-1": (0.100, 0.200, 0.085, 0.170),
    "us-east-2": (0.100, 0.200, 0.085, 0.170),
    "us-west-1": (0.112, 0.224, 0.095, 0.190),
    "us-west-2": (0.100, 0.200, 0.085, 0.170),
    "ca-central-1": (0.108, 0.216, 0.092, 0.184),
    "ca-west-1": (0.108, 0.216, 0.092, 0.184),
    "mx-central-1": (0.105, 0.210, 0.089, 0.179),
    "sa-east-1": (0.210, 0.419, 0.178, 0.356),
    "eu-west-1": (0.112, 0.224, 0.095, 0.190),
    "eu-west-2": (0.118, 0.235, 0.100, 0.200),
    "eu-west-3": (0.118, 0.235, 0.100, 0.200),
    "eu-central-1": (0.122, 0.244, 0.104, 0.207),
    "eu-central-2": (0.134, 0.269, 0.114, 0.228),
    "eu-north-1": (0.103, 0.206, 0.087, 0.175),
    "eu-south-1": (0.118, 0.235, 0.100, 0.200),
    "eu-south-2": (0.112, 0.224, 0.095, 0.190),
    "af-south-1": (0.133, 0.266, 0.113, 0.226),
    "ap-east-1": (0.132, 0.264, 0.112, 0.224),
    "ap-east-2": (0.108, 0.216, 0.092, 0.184),
    "ap-northeast-1": (0.120, 0.240, 0.102, 0.204),
    "ap-northeast-2": (0.120, 0.240, 0.102, 0.204),
    "ap-northeast-3": (0.120, 0.240, 0.102, 0.204),
    "ap-south-1": (0.114, 0.228, 0.097, 0.194),
    "ap-south-2": (0.114, 0.228, 0.097, 0.194),
    "ap-southeast-1": (0.120, 0.240, 0.102, 0.204),
    "ap-southeast-2": (0.120, 0.240, 0.102, 0.204),
    "ap-southeast-3": (0.120, 0.240, 0.102, 0.204),
    "ap-southeast-4": (0.120, 0.240, 0.102, 0.204),
    "ap-southeast-5": (0.108, 0.216, 0.092, 0.184),
    "ap-southeast-6": (0.126, 0.252, 0.102, 0.204),
    "ap-southeast-7": (0.108, 0.216, 0.092, 0.184),
    "il-central-1": (0.118, 0.235, 0.100, 0.200),
    "me-central-1": (0.123, 0.246, 0.105, 0.209),
    "me-south-1": (0.123, 0.246, 0.105, 0.209),
    "us-gov-east-1": (0.120, 0.240, 0.102, 0.204),
    "us-gov-west-1": (0.120, 0.240, 0.102, 0.204),
}
RATES_NOTE = ("Rates from the AWS Price List API, checked 2026-12-16. Outside ap-southeast-6, AWS had not "
              "published a PostgreSQL 14 vCPU rate, so vCPU prices use the PostgreSQL 11-13 rates. "
              "Check current pricing before setting a budget.")
HOURS_PER_MONTH = 730
HOURS_PER_YEAR = 8760
ENGINES = ("postgres", "aurora-postgresql")
DISABLED = "open-source-rds-extended-support-disabled"

SAMPLE = {"DBInstances": [
    {"DBInstanceIdentifier": "orders-prod", "Engine": "postgres", "EngineVersion": "14.10",
     "DBInstanceClass": "db.r6g.xlarge", "MultiAZ": True, "AvailabilityZone": "us-east-1a"},
    {"DBInstanceIdentifier": "orders-replica", "Engine": "postgres", "EngineVersion": "14.10",
     "DBInstanceClass": "db.r6g.large", "MultiAZ": False, "AvailabilityZone": "us-east-1b"},
    {"DBInstanceIdentifier": "billing", "Engine": "postgres", "EngineVersion": "16.4",
     "DBInstanceClass": "db.m6g.large", "MultiAZ": False, "AvailabilityZone": "us-east-1a"},
]}


def vcpus(instance_class):
    """vCPU count from the class name, or None when the name does not settle it."""
    if instance_class in ("db.t2.micro", "db.t2.small"):
        return 1
    match = re.fullmatch(r"db\.[a-z0-9]+\.(micro|small|medium|large|(\d*)xlarge)", instance_class)
    if not match:
        return None
    if match.group(1).endswith("xlarge"):
        return 4 * int(match.group(2) or 1)
    return 2


def region_of(row, override):
    """--region wins; otherwise strip the zone letter from AvailabilityZone."""
    if override:
        return override
    match = re.fullmatch(r"([a-z]{2}(?:-[a-z]+)+-\d)[a-z]", str(row.get("AvailabilityZone") or ""))
    return match.group(1) if match else None


def audit(rows, region=None):
    report = {"instances": [], "not_priced": [], "forced_upgrade": [], "older_majors": [],
              "unknown_version": [], "warnings": []}
    cluster_rows = {}
    for row in rows:
        if row.get("Engine") not in ENGINES:
            continue
        name = row.get("DBInstanceIdentifier") or "(unnamed)"
        version = str(row.get("EngineVersion") or "")
        major = version.split(".")[0]
        if not major.isdigit():
            report["unknown_version"].append({"id": name, "reason": "engine version missing"})
            continue
        if int(major) < 14:
            report["older_majors"].append({"id": name, "version": version})
        if int(major) != 14:
            continue
        # On RDS, a postgres row with a cluster id is a Multi-AZ DB cluster member (Aurora is aurora-postgresql).
        cluster = row.get("DBClusterIdentifier")
        if cluster and row.get("Engine") == "postgres":
            cluster_rows.setdefault(cluster, set()).add(name)
        if row.get("EngineLifecycleSupport") == DISABLED:
            report["forced_upgrade"].append({"id": name, "version": version})
            continue

        where = region_of(row, region)
        rates = RATES.get(where)
        instance_class = str(row.get("DBInstanceClass") or "")
        cpu = vcpus(instance_class)
        if rates is None:
            reason = f"no rate for region {where or 'unknown'}, pass --region"
        elif instance_class == "db.serverless":
            reason = (f"Serverless v2, billed on use: USD {rates[2]:.3f} per ACU-hour in "
                      f"years 1-2, USD {rates[3]:.3f} in year 3")
        elif cpu is None:
            reason = f"vCPU count unknown for class {instance_class or '(missing)'}"
        else:
            reason = None
        if reason:
            report["not_priced"].append({"id": name, "reason": reason})
            continue

        multi_az = row.get("MultiAZ")
        if multi_az is not None and str(multi_az).lower() not in ("true", "false"):
            report["warnings"].append(f"{name}: MultiAZ value {multi_az!r} not understood, priced as "
                                      "single-AZ; set it to true or false")
        # A cluster member never doubles: each Aurora or Multi-AZ DB cluster member has its own row.
        standby = str(multi_az).lower() == "true" and not cluster
        billable = cpu * (2 if standby else 1)
        report["instances"].append({
            "id": name, "version": version, "class": instance_class, "region": where,
            "multi_az_standby": standby, "billable_vcpus": billable,
            "monthly_years_1_2": round(billable * rates[0] * HOURS_PER_MONTH, 2),
            "annual_years_1_2": round(billable * rates[0] * HOURS_PER_YEAR, 2),
            "annual_year_3": round(billable * rates[1] * HOURS_PER_YEAR, 2),
        })

    for cluster, members in sorted(cluster_rows.items()):
        if len(members) < 3:
            report["warnings"].append(
                f"Multi-AZ DB cluster {cluster}: {len(members)} of 3 member rows found, so the total "
                "may be too low; list every member (describe-db-instances does)")
    priced = report["instances"]
    priced.sort(key=lambda item: -item["annual_years_1_2"])
    totals = {key: round(sum(item[key] for item in priced), 2) for key in (
        "billable_vcpus", "monthly_years_1_2", "annual_years_1_2", "annual_year_3")}
    totals["three_years"] = round(2 * totals["annual_years_1_2"] + totals["annual_year_3"], 2)
    report["totals_usd"] = totals
    report["charges_start"] = "2027-03-01"
    report["year_3_rate_starts"] = "2029-03-01"
    report["extended_support_ends"] = "2030-02-28"
    report["rates_note"] = RATES_NOTE
    return report


def load(path):
    if path == "-":
        data = json.load(sys.stdin)
    else:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    rows = data.get("DBInstances") if isinstance(data, dict) else data
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("expected a DBInstances array or a list of instance objects")
    return rows


def render(report):
    totals = report["totals_usd"]
    lines = ["RDS PostgreSQL 14 Extended Support surcharge (USD, compute only)",
             "Charges start 2027-03-01, year 3 rate starts 2029-03-01",
             report["rates_note"], ""]
    for item in report["instances"]:
        lines.append(
            f"  {item['id']}: {item['class']} {item['region']}, {item['billable_vcpus']} billable vCPU, "
            f"{item['annual_years_1_2']:,.2f}/yr, then {item['annual_year_3']:,.2f} in year 3")
    lines.append(
        f"Total: {totals['monthly_years_1_2']:,.2f}/mo, {totals['annual_years_1_2']:,.2f}/yr in years 1-2, "
        f"{totals['annual_year_3']:,.2f} in year 3, {totals['three_years']:,.2f} over three years")
    for item in report["not_priced"]:
        lines.append(f"NOT IN TOTAL  {item['id']}: {item['reason']}")
    for item in report["forced_upgrade"]:
        lines.append(f"FORCED UPGRADE  {item['id']}: Extended Support is disabled, AWS schedules "
                     "a major upgrade with downtime after 2027-02-28")
    for item in report["unknown_version"]:
        lines.append(f"CHECK VERSION  {item['id']}: engine version missing, so it may be PostgreSQL 14")
    for item in report["older_majors"]:
        lines.append(f"OLDER MAJOR  {item['id']}: PostgreSQL {item['version']} is not priced here")
    for warning in report["warnings"]:
        lines.append(f"WARNING  {warning}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", nargs="?", help='describe-db-instances JSON file, or "-" for stdin')
    parser.add_argument("--region", choices=sorted(RATES), metavar="REGION",
                        help="AWS region (default: read from AvailabilityZone)")
    parser.add_argument("--json", action="store_true", help="output JSON")
    parser.add_argument("--sample", action="store_true", help="run on built-in sample data")
    args = parser.parse_args()
    if not args.sample and not args.input:
        parser.error("give an input file, or use --sample")
    try:
        rows = SAMPLE["DBInstances"] if args.sample else load(args.input)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    report = audit(rows, args.region)
    print(json.dumps(report, indent=2) if args.json else render(report))
    return 1 if report["instances"] or report["not_priced"] or report["forced_upgrade"] else 0


if __name__ == "__main__":
    sys.exit(main())
