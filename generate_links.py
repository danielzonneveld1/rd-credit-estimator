#!/usr/bin/env python3
"""Turn a CSV of target companies into one pre-filled estimator link per row.

Usage:
    python3 generate_links.py targets.csv --base-url https://your-app.vercel.app > links.csv

Input columns (all optional except company; unknown columns are passed through):
    company, engineers, salary, rd_pct, contractors, compute, supplies,
    py1, py2, py3, first_revenue, receipts

Output: the input columns plus
    credit_low, credit_high  rough estimate, for use in the email copy
    estimator_link           personalized URL that opens with the numbers loaded

The estimate mirrors the page's math (federal ASC only). The page is the
source of truth; keep the two in sync if you change either.
"""
import argparse
import csv
import sys
from urllib.parse import urlencode

FIELDS = ["engineers", "salary", "rd_pct", "contractors", "compute", "supplies",
          "py1", "py2", "py3", "first_revenue", "receipts"]


def num(v):
    try:
        x = float(str(v).replace(",", "").replace("$", "").strip())
        return x if x >= 0 else None
    except (TypeError, ValueError):
        return None


def asc(qre, priors):
    known = [p for p in priors if p is not None]
    if len(known) < 3 or any(p == 0 for p in known):
        return 0.06 * qre
    return max(0.0, 0.14 * (qre - 0.5 * sum(known) / 3))


def estimate(v):
    wages = (v["engineers"] or 0) * (v["salary"] or 0) * min(100, v["rd_pct"] or 0) / 100
    qre = wages + (v["contractors"] or 0) * 0.65 + (v["supplies"] or 0) + (v["compute"] or 0)
    priors = [v["py1"], v["py2"], v["py3"]]
    return asc(qre * 0.85, priors) * 0.79, asc(qre, priors)


def fmt(x):
    return f"{int(x):d}" if float(x).is_integer() else f"{x:g}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", help="input CSV of target companies")
    ap.add_argument("--base-url", required=True, help="deployed estimator URL")
    args = ap.parse_args()

    with open(args.csv, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        out_fields = list(reader.fieldnames or []) + ["credit_low", "credit_high", "estimator_link"]
        writer = csv.DictWriter(sys.stdout, fieldnames=out_fields)
        writer.writeheader()
        for row in reader:
            company = (row.get("company") or "").strip()
            if not company:
                continue
            v = {k: num(row.get(k)) for k in FIELDS}
            params = {"company": company}
            params.update({k: fmt(v[k]) for k in FIELDS if v[k] is not None})
            lo, hi = estimate(v)
            row["credit_low"] = round(lo)
            row["credit_high"] = round(hi)
            row["estimator_link"] = args.base_url.rstrip("/") + "/?" + urlencode(params)
            writer.writerow(row)


if __name__ == "__main__":
    main()
