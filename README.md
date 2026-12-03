# R&D Credit Estimator for AI Startups (concept)

A one-page estimator for the federal R&D credit, aimed at AI companies. It asks for development compute (GPU and cloud spend) as its own input. Personalized links open with a company's numbers already loaded.

- `index.html` is the whole app: plain HTML and JS, with no build step and no dependencies.
- `generate_links.py` turns a CSV of target companies into one pre-filled link per row, plus a rough estimate for the email copy.
- `sample_targets.csv` holds four fictional companies to demo the script.

## Pre-filled links

Every input can be set from the URL:

```
/?company=Acme&engineers=12&salary=185000&rd_pct=80&contractors=150000&compute=400000&supplies=10000&py1=&py2=&py3=&first_revenue=2024&receipts=1200000
```

The URL updates as the user types, so **Copy link** always shares the current estimate.

```bash
python3 generate_links.py sample_targets.csv --base-url https://YOUR-APP.vercel.app > links.csv
```

## Calculation (federal ASC only)

- Qualified spend = wages × R&D % + US contractors × 65% + supplies + development compute. Cloud compute counts as "amounts paid for the right to use computers" under IRC §41(b)(2)(A)(iii).
- If any of the prior 3 years had no QREs, or that history is missing: credit = 6% × QREs. Otherwise: credit = 14% × (QREs − 50% of the prior 3-year average).
- Range: the high end is the full credit. The low end assumes 15% of the spend doesn't qualify and takes the §280C(c) reduced credit (× 0.79).
- Payroll offset: gross receipts under $5M and no gross receipts before the 5-year window ending with this year (first revenue in 2022 or later, for 2026). Up to $500K a year.
- Past years: 6% of each year's spend, a conservative floor because the history before each year isn't collected.
- Out of scope: state credits and Section 174/174A.

## Deploy

No Node is needed. Pick either:
- **Vercel:** push this folder to a GitHub repo, then go to vercel.com → Add New → Project → import the repo. Framework preset: "Other", no build command.
- **Vercel CLI**, from this folder: `npx vercel --prod`. This needs Node.

## Submission note (3 lines)

> I built a concept R&D credit estimator for AI startups: [link]. Founders enter a few numbers and see their federal credit range, payroll-offset eligibility, and credit they may have missed in past years.
> I aimed it at compute because GPU and cloud spend is often an AI company's second-biggest qualifying cost, yet every competitor calculator asks for a single R&D total. Rivet already counts development compute and serves Cursor and Cognition, but has no AI-specific tooling.
> Every input loads from the URL, and a small script turns a CSV of target companies into one personalized link each. Outbound becomes "here's your estimated $480K credit" instead of "book a call," which is how 1,000 prospects becomes 30,000.
