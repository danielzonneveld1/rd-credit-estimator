# Torque: R&D Credit Estimator for AI Startups (concept)

A concept for Rivet by Daniel Zonneveld. Not an official Rivet product. Illustrative estimate, not tax advice.

Live: https://rd-credit-estimator.vercel.app

A one-page estimator for the federal R&D credit, aimed at AI companies. It asks for GPU and cloud compute as its own input. Personalized links open with a company's numbers already loaded, which turns the calculator into outbound.

## Files

- `index.html`: the whole app. Plain HTML and JS, no build step.
- `generate_links.py`: turns any CSV of companies into pre-filled links, plus an estimate and an assumptions column.
- `targets_input.csv`: 10 researched target companies with their inputs and sources.
- `targets.csv`: the generated outbound list.

## Pre-filled links

```
/?company=Acme&engineers=12&salary=180000&rd_pct=80&compute=400000&contractors=0
```

When `company` is present, the page shows "Estimate for {company}". A missing parameter leaves that input empty.

```bash
python3 generate_links.py targets_input.csv --base-url https://rd-credit-estimator.vercel.app \
  --columns company,website,segment,est_engineers,assumptions,est_credit,proof_client,prefilled_link > targets.csv
```

The input CSV needs only a `company` column. Every other column is optional and passed through. The script handles 10 rows or 10,000 the same way.

## Target list caveats

- Every headcount, salary, R&D %, compute and revenue figure is a rough estimate from public sources: funding announcements, the YC directory, and headcount trackers. Each row's `assumptions` column names its sources.
- No listed company appears as a client on rivet.tax. Each proof client does appear there, as of Dec 2026.

## Calculation (federal ASC only)

- Qualifying spend = salaries × R&D % + US contractors × 65% + supplies + compute. Compute counts under IRC §41(b)(2)(A)(iii).
- Credit = 14% × (spend − 50% of the prior 3-year average). If a prior year had no R&D spend, or the history isn't given, the credit is 6% × spend.
- The range runs from a low end (15% of spend doesn't qualify, × 0.79 for the §280C reduced credit) up to the full credit.
- Payroll offset requires revenue under $5M and first revenue within the 5-year window that includes this year. It's capped at $500K a year.
- Not covered: state credits and Section 174/174A.

## Public target list

`/targets` shows the 10 researched companies with their links. Rebuild it after editing the CSV:

```bash
python3 build_targets_page.py targets_input.csv --base-url https://rd-credit-estimator.vercel.app > targets.html
```
