#!/usr/bin/env python3
"""Build targets.html (served at /targets) from targets_input.csv.

Usage:
    python3 build_targets_page.py targets_input.csv --base-url https://rd-credit-estimator.vercel.app > targets.html
"""
import argparse
import csv
from html import escape

from generate_links import FIELDS, ALIASES, num, estimate, short, fmt, assumptions
from urllib.parse import urlencode

YEAR = 2026


def load(path, base):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            v = {k: next((num(r[a]) for a in ALIASES.get(k, [k]) if r.get(a) not in (None, "")), None) for k in FIELDS}
            lo, hi = estimate(v)
            params = {"company": r["company"], **{k: fmt(v[k]) for k in FIELDS if v[k] is not None}}
            offset = (v["receipts"] or 0) < 5e6 and (v["first_revenue"] is None or v["first_revenue"] >= YEAR - 4)
            rows.append({**r, "lo": lo, "hi": hi, "offset": offset,
                         "assumptions": assumptions(v, r.get("source_notes", "")),
                         "link": base.rstrip("/") + "/?" + urlencode(params)})
    return sorted(rows, key=lambda r: -r["hi"])


def card(r):
    e = lambda k: escape(r.get(k) or "")
    host = (r.get("website") or "").replace("https://", "").replace("http://", "").replace("www.", "").rstrip("/")
    return f"""
    <article class="co">
      <div class="top">
        <div><h3>{e('company')}</h3><a class="site" href="{e('website')}" target="_blank" rel="noopener">{escape(host)}</a></div>
        <div class="credit"><span class="k">Est. {YEAR} credit</span><span class="v">{short(r['lo'])}–{short(r['hi'])}</span></div>
      </div>
      <p class="seg">{e('segment')}</p>
      <dl>
        <div><dt>Stage</dt><dd>{e('stage')}</dd></div>
        <div><dt>Est. R&amp;D staff</dt><dd>{e('est_engineers')}</dd></div>
        <div><dt>Payroll offset</dt><dd>{'Likely' if r['offset'] else 'No'}</dd></div>
        <div><dt>Similar Rivet client</dt><dd>{e('proof_client')}</dd></div>
      </dl>
      <div class="foot">
        <details><summary>Assumptions</summary><p>{escape(r['assumptions'])}</p></details>
        <a class="btn" href="{escape(r['link'])}">Open their estimate →</a>
      </div>
    </article>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--base-url", required=True)
    a = ap.parse_args()
    rows = load(a.csv, a.base_url)
    lo, hi = sum(r["lo"] for r in rows), sum(r["hi"] for r in rows)
    eligible = sum(r["offset"] for r in rows)
    print(PAGE.format(n=len(rows), lo=short(lo), hi=short(hi), eligible=eligible,
                      cards="".join(card(r) for r in rows), year=YEAR))


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Torque · Sample outbound list</title>
<meta name="robots" content="noindex">
<style>
  :root {{ --bg:#f6f5f1; --card:#fff; --ink:#17181a; --muted:#63666c; --line:#e4e2dc; --accent:#2f5bea; --compute:#e2582b; --warn:#8a5a00; --warn-soft:#fbf1dc; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.5 ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,sans-serif; }}
  .wrap {{ max-width:1120px; margin:0 auto; padding:28px 20px 64px; }}
  .brandbar {{ display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap; padding-bottom:16px; margin-bottom:18px; border-bottom:1px solid var(--line); }}
  .brand {{ display:flex; align-items:center; gap:9px; font-weight:700; font-size:18px; color:inherit; text-decoration:none; }}
  .byline {{ font-size:12.5px; color:var(--muted); }}
  .tag {{ font-size:12px; font-weight:600; letter-spacing:.03em; text-transform:uppercase; color:var(--warn); background:var(--warn-soft); border-radius:999px; padding:3px 10px; }}
  h1 {{ font-size:clamp(28px,3.6vw,40px); line-height:1.12; margin:16px 0 10px; letter-spacing:-.02em; }}
  .lede {{ color:var(--muted); max-width:680px; margin:0 0 22px; font-size:16px; }}
  .stats {{ display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin-bottom:24px; }}
  @media (max-width:640px) {{ .stats {{ grid-template-columns:1fr; }} }}
  .stat {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:16px 18px; }}
  .stat .v {{ font-size:28px; font-weight:700; letter-spacing:-.02em; font-variant-numeric:tabular-nums; }}
  .stat .k {{ font-size:13px; color:var(--muted); }}
  .grid {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:16px; }}
  @media (max-width:820px) {{ .grid {{ grid-template-columns:1fr; }} }}
  .co {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:20px; display:flex; flex-direction:column; }}
  .top {{ display:flex; justify-content:space-between; gap:12px; align-items:flex-start; }}
  h3 {{ margin:0; font-size:18px; letter-spacing:-.01em; }}
  .site {{ font-size:13px; color:var(--muted); text-decoration:none; }}
  .site:hover {{ text-decoration:underline; }}
  .credit {{ text-align:right; }}
  .credit .k {{ display:block; font-size:12px; color:var(--muted); }}
  .credit .v {{ font-size:20px; font-weight:700; white-space:nowrap; font-variant-numeric:tabular-nums; }}
  .seg {{ margin:8px 0 12px; font-size:14px; }}
  dl {{ display:grid; grid-template-columns:repeat(4,auto); gap:8px 16px; margin:0 0 14px; justify-content:start; }}
  @media (max-width:520px) {{ dl {{ grid-template-columns:repeat(2,auto); }} }}
  dt {{ font-size:12px; color:var(--muted); }}
  dd {{ margin:0; font-size:14px; font-weight:500; }}
  .foot {{ margin-top:auto; display:flex; justify-content:space-between; align-items:flex-start; gap:12px; flex-wrap:wrap; }}
  details {{ font-size:13px; color:var(--muted); flex:1 1 200px; }}
  summary {{ cursor:pointer; color:var(--ink); font-weight:500; }}
  details p {{ margin:6px 0 0; line-height:1.5; }}
  .btn {{ background:var(--ink); color:#fff; text-decoration:none; font-weight:600; font-size:14px; border-radius:10px; padding:9px 14px; white-space:nowrap; }}
  .btn:hover {{ background:#000; }}
  .how {{ margin-top:28px; background:var(--card); border:1px solid var(--line); border-radius:14px; padding:20px 22px; font-size:14px; }}
  .how h2 {{ font-size:17px; margin:0 0 8px; }}
  .how ul {{ margin:0; padding-left:18px; color:var(--muted); }}
  .how li {{ margin:4px 0; }}
  code {{ font-size:12.5px; background:#f3f2ee; border-radius:5px; padding:1px 5px; }}
  .disclaimer {{ margin-top:22px; font-size:12.5px; color:var(--muted); }}
  .disclaimer strong {{ color:var(--ink); }}
</style>
</head>
<body>
<div class="wrap">
  <div class="brandbar">
    <a class="brand" href="/"><svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true"><circle cx="13" cy="13" r="11" fill="#17181a"/><circle cx="13" cy="13" r="4.2" fill="#e2582b"/></svg><span>Torque</span></a>
    <span class="byline">A concept for Rivet by Daniel Zonneveld · not an official Rivet product</span>
  </div>
  <span class="tag">Rough public estimates, not tax advice</span>
  <h1>Sample outbound list: {n} AI startups</h1>
  <p class="lede">Seed to Series A AI companies with heavy compute spend that aren't listed as Rivet clients. Each link opens the estimator with that company's numbers already loaded, ready to drop into a first email.</p>

  <div class="stats">
    <div class="stat"><div class="v">{n}</div><div class="k">target companies</div></div>
    <div class="stat"><div class="v">{lo}–{hi}</div><div class="k">combined estimated {year} federal credit</div></div>
    <div class="stat"><div class="v">{eligible} of {n}</div><div class="k">likely able to use it against payroll tax</div></div>
  </div>

  <div class="grid">{cards}
  </div>

  <section class="how">
    <h2>How this list was made</h2>
    <ul>
      <li>US AI companies at seed to Series A that train models or run AI infrastructure, so compute is a large share of their R&amp;D spend.</li>
      <li>Companies shown as clients on rivet.tax were excluded. Each "similar Rivet client" is a company rivet.tax lists publicly.</li>
      <li>Headcount comes from funding announcements, the YC directory and headcount trackers. Salary, R&amp;D time, compute and revenue are assumptions, shown under each company.</li>
      <li>The list and every link come from one CSV via <code>generate_links.py</code>. The same script works on 10 rows or 10,000.</li>
    </ul>
  </section>

  <p class="disclaimer"><strong>Rough public estimates, not tax advice.</strong> Figures are outside-in guesses, not information from these companies. Federal credit only, Alternative Simplified Credit method. Torque is a concept built by Daniel Zonneveld as part of an application to Rivet. It is not affiliated with or endorsed by Rivet or the companies listed.</p>
</div>
</body>
</html>"""

if __name__ == "__main__":
    main()
