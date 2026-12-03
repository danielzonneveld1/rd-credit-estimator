#!/usr/bin/env python3
"""Turn any CSV of companies into pre-filled estimator links. Scales from 10 rows to 10,000.

Usage:
    python3 generate_links.py targets_input.csv --base-url https://rd-credit-estimator.vercel.app > targets.csv
    python3 generate_links.py big_list.csv --base-url ... --columns company,est_credit,prefilled_link

Recognised input columns (only `company` is required; the rest are optional):
    company, engineers (or est_engineers), salary, rd_pct, compute, contractors, supplies,
    py1, py2, py3, first_revenue, receipts, source_notes
Any other columns (website, segment, proof_client, email, ...) are passed through.

Added output columns:
    est_credit      rough credit range for this year, e.g. "$553K-$806K"
    est_credit_high full-credit figure in dollars, for totals and sorting
    assumptions     the inputs in words, labelled as a rough public estimate
    prefilled_link  URL that opens the estimator with this company's numbers loaded

The math mirrors index.html (federal ASC only). The page is the source of truth.
"""
import argparse
import csv
import sys
from urllib.parse import urlencode

FIELDS = ["engineers", "salary", "rd_pct", "compute", "contractors", "supplies",
          "py1", "py2", "py3", "first_revenue", "receipts"]
ALIASES = {"engineers": ["engineers", "est_engineers"]}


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


def short(n):
    if n >= 1e6:
        s = f"{n / 1e6:.2f}".rstrip("0").rstrip(".")
        return f"${s}M"
    if n >= 1e3:
        return f"${round(n / 1e3)}K"
    return f"${round(n)}"


def fmt(x):
    return str(int(x)) if float(x).is_integer() else f"{x:g}"


def assumptions(v, notes):
    parts = []
    if v["engineers"] is not None:
        parts.append(f"{fmt(v['engineers'])} R&D staff x {short(v['salary'] or 0)} avg salary x {fmt(v['rd_pct'] or 0)}% R&D time")
    if v["compute"]:
        parts.append(f"{short(v['compute'])}/yr development compute")
    if v["supplies"]:
        parts.append(f"{short(v['supplies'])} supplies")
    if v["contractors"]:
        parts.append(f"{short(v['contractors'])} US contractors")
    if v["receipts"] is not None:
        parts.append(f"revenue ~{short(v['receipts'])}")
    text = "ROUGH PUBLIC ESTIMATE: " + "; ".join(parts) + "."
    return text + (f" Basis: {notes.strip()}" if notes and notes.strip() else "")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", help="input CSV")
    ap.add_argument("--base-url", required=True, help="deployed estimator URL")
    ap.add_argument("--columns", help="comma-separated output columns (default: all input columns + added ones)")
    args = ap.parse_args()

    with open(args.csv, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        added = ["est_credit", "est_credit_high", "assumptions", "prefilled_link"]
        cols = args.columns.split(",") if args.columns else [c for c in reader.fieldnames if c not in added] + added
        writer = csv.DictWriter(sys.stdout, fieldnames=cols, extrasaction="ignore")
        writer.writeheader()
        total = 0.0
        for row in reader:
            company = (row.get("company") or "").strip()
            if not company:
                continue
            v = {}
            for k in FIELDS:
                v[k] = next((num(row[a]) for a in ALIASES.get(k, [k]) if row.get(a) not in (None, "")), None)
            lo, hi = estimate(v)
            total += hi
            params = {"company": company, **{k: fmt(v[k]) for k in FIELDS if v[k] is not None}}
            row.update({
                "est_credit": f"{short(lo)}-{short(hi)}",
                "est_credit_high": round(hi),
                "assumptions": assumptions(v, row.get("source_notes", "")),
                "prefilled_link": args.base_url.rstrip("/") + "/?" + urlencode(params),
            })
            writer.writerow(row)
        print(f"{reader.line_num - 1} rows, total full-credit estimate {short(total)}", file=sys.stderr)


if __name__ == "__main__":
    main()
