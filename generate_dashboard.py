"""
Generates a self-contained HTML dashboard from the anomaly detection results.

Run:
  python generate_dashboard.py

Then open dashboard.html in your browser.
"""

import json
from datetime import datetime
from data_reader import load_data, clean_data, get_metric_columns
from anomaly_detector import calculate_baseline, detect_anomalies
from summarizer import describe_change, get_business_context, find_cross_metric_insights


UNITS = {
    "Revenue": "$",
    "Orders": "",
    "Conversion_Rate": "%",
    "Traffic": "",
    "Cost": "$",
    "Refunds": "$",
}

LABELS = {
    "Revenue": "Revenue",
    "Orders": "Orders",
    "Conversion_Rate": "Conversion Rate",
    "Traffic": "Traffic",
    "Cost": "Cost",
    "Refunds": "Refunds",
}


def fmt(metric, value):
    """Format a value for display."""
    if metric == "Conversion_Rate":
        return f"{value * 100:.2f}%"
    if metric in ("Revenue", "Cost", "Refunds"):
        return f"${value:,.0f}"
    return f"{value:,.0f}"


def build_series(df, metric, days=30):
    """Return the last N values for sparkline plotting."""
    return [float(v) for v in df[metric].tail(days).tolist()]


def build_html(date, df, results, window):
    metrics = get_metric_columns()
    anomalies = [r for r in results if r["is_anomaly"]]
    normal = [r for r in results if not r["is_anomaly"]]
    insights = find_cross_metric_insights(results)

    order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    anomalies.sort(key=lambda x: order.get(x["severity"], 99))

    critical = sum(1 for a in anomalies if a["severity"] == "CRITICAL")

    # Build chart data payload
    dates = [d.strftime("%b %d") for d in df["Date"].tail(30)]
    chart_data = {}
    for m in metrics:
        r = next(x for x in results if x["metric"] == m)
        chart_data[m] = {
            "label": LABELS[m],
            "series": build_series(df, m),
            "baseline": float(r["baseline_avg"]),
            "anomaly": bool(r["is_anomaly"]),
            "severity": r["severity"],
            "isRate": m == "Conversion_Rate",
        }

    status_word = "FAULT" if critical else ("ATTENTION" if anomalies else "NOMINAL")
    status_class = "fault" if critical else ("watch" if anomalies else "ok")

    # --- Anomaly rows ---
    anomaly_rows = ""
    for i, r in enumerate(anomalies):
        sev = r["severity"]
        pct = r["pct_change"]
        dirn = "rise" if r["direction"] == "UP" else "fall"
        ctx = get_business_context(r)
        anomaly_rows += f"""
        <article class="reading {sev.lower()}" style="--i:{i}">
          <div class="reading-bar" aria-hidden="true"></div>
          <div class="reading-head">
            <span class="sev">{sev}</span>
            <h3>{LABELS[r['metric']]}</h3>
            <span class="delta {dirn}">{pct:+.1f}%</span>
          </div>
          <div class="reading-nums">
            <div><span class="k">now</span><span class="v">{fmt(r['metric'], r['current_value'])}</span></div>
            <div><span class="k">baseline</span><span class="v">{fmt(r['metric'], r['baseline_avg'])}</span></div>
            <div><span class="k">deviation</span><span class="v">{r['std_away']:+.1f}&sigma;</span></div>
          </div>
          <p class="reading-note">{describe_change(r)}</p>
          <p class="reading-ctx">{ctx}</p>
        </article>"""

    # --- Normal rows ---
    normal_rows = ""
    for r in normal:
        normal_rows += f"""
        <li>
          <span class="n-name">{LABELS[r['metric']]}</span>
          <span class="n-val">{fmt(r['metric'], r['current_value'])}</span>
          <span class="n-delta">{r['pct_change']:+.1f}%</span>
        </li>"""

    # --- Insights ---
    insight_html = ""
    if insights:
        items = "".join(f"<p>{t}</p>" for t in insights)
        insight_html = f"""
      <section class="panel correlate">
        <h2 class="panel-title">Correlated movement</h2>
        {items}
      </section>"""

    generated = datetime.now().strftime("%d %b %Y · %H:%M")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Anomaly Agent — {date.strftime('%d %b %Y')}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root {{
    --paper:   #0d0f0e;
    --panel:   #141817;
    --rule:    #232a28;
    --ink:     #e8eae7;
    --ink-dim: #8a938f;
    --trace:   #6fd3a8;
    --fault:   #ff5f52;
    --watch:   #f2b134;
    --ok:      #6fd3a8;
  }}

  * {{ box-sizing: border-box; }}

  body {{
    margin: 0;
    background: var(--paper);
    color: var(--ink);
    font-family: 'Inter', system-ui, sans-serif;
    font-size: 15px;
    line-height: 1.55;
    -webkit-font-smoothing: antialiased;
    background-image:
      repeating-linear-gradient(0deg, transparent 0 39px, rgba(255,255,255,.018) 39px 40px),
      repeating-linear-gradient(90deg, transparent 0 39px, rgba(255,255,255,.018) 39px 40px);
  }}

  .wrap {{ max-width: 1120px; margin: 0 auto; padding: 0 28px 80px; }}

  /* ---------- Masthead ---------- */
  header {{
    padding: 56px 0 28px;
    border-bottom: 1px solid var(--rule);
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 24px;
    align-items: end;
  }}
  .eyebrow {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    letter-spacing: .18em;
    text-transform: uppercase;
    color: var(--ink-dim);
    margin: 0 0 10px;
  }}
  h1 {{
    font-family: 'Instrument Serif', serif;
    font-weight: 400;
    font-size: clamp(38px, 6vw, 62px);
    line-height: 1;
    margin: 0;
    letter-spacing: -.01em;
  }}
  h1 em {{ font-style: italic; color: var(--trace); }}

  .lamp {{
    display: flex; align-items: center; gap: 10px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px; letter-spacing: .16em;
    padding: 9px 15px;
    border: 1px solid var(--rule);
    border-radius: 2px;
    white-space: nowrap;
  }}
  .lamp .dot {{
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--ok);
    box-shadow: 0 0 0 0 currentColor;
  }}
  .lamp.fault {{ color: var(--fault); border-color: rgba(255,95,82,.4); }}
  .lamp.fault .dot {{ background: var(--fault); animation: pulse 1.6s ease-out infinite; }}
  .lamp.watch {{ color: var(--watch); border-color: rgba(242,177,52,.4); }}
  .lamp.watch .dot {{ background: var(--watch); }}
  .lamp.ok    {{ color: var(--ok); }}

  @keyframes pulse {{
    0%   {{ box-shadow: 0 0 0 0 rgba(255,95,82,.55); }}
    100% {{ box-shadow: 0 0 0 12px rgba(255,95,82,0); }}
  }}

  /* ---------- Meta strip ---------- */
  .meta {{
    display: flex; flex-wrap: wrap; gap: 0;
    border-bottom: 1px solid var(--rule);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px;
    letter-spacing: .08em;
    color: var(--ink-dim);
  }}
  .meta div {{ padding: 14px 22px 14px 0; margin-right: 22px; border-right: 1px solid var(--rule); }}
  .meta div:last-child {{ border-right: 0; }}
  .meta b {{ color: var(--ink); font-weight: 500; }}

  /* ---------- Section titles ---------- */
  .panel-title {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    letter-spacing: .2em;
    text-transform: uppercase;
    color: var(--ink-dim);
    font-weight: 500;
    margin: 0 0 20px;
  }}
  section.panel {{ padding: 44px 0; border-bottom: 1px solid var(--rule); }}

  /* ---------- Readings ---------- */
  .reading {{
    position: relative;
    border: 1px solid var(--rule);
    border-radius: 3px;
    background: var(--panel);
    padding: 22px 24px 22px 30px;
    margin-bottom: 14px;
    opacity: 0;
    transform: translateY(10px);
    animation: rise .5s cubic-bezier(.2,.7,.3,1) forwards;
    animation-delay: calc(var(--i) * 90ms + 120ms);
  }}
  @keyframes rise {{ to {{ opacity: 1; transform: none; }} }}

  .reading-bar {{
    position: absolute; left: 0; top: 0; bottom: 0; width: 3px;
    background: var(--ink-dim);
  }}
  .reading.critical .reading-bar {{ background: var(--fault); }}
  .reading.high     .reading-bar {{ background: var(--fault); opacity: .7; }}
  .reading.medium   .reading-bar {{ background: var(--watch); }}
  .reading.low      .reading-bar {{ background: var(--watch); opacity: .6; }}

  .reading-head {{ display: flex; align-items: baseline; gap: 14px; flex-wrap: wrap; }}
  .sev {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10px; letter-spacing: .16em;
    padding: 3px 8px; border-radius: 2px;
    border: 1px solid currentColor;
    color: var(--ink-dim);
  }}
  .critical .sev {{ color: var(--fault); }}
  .high .sev     {{ color: var(--fault); }}
  .medium .sev   {{ color: var(--watch); }}
  .low .sev      {{ color: var(--watch); }}

  .reading h3 {{
    font-family: 'Instrument Serif', serif;
    font-weight: 400; font-size: 25px; margin: 0; flex: 1;
  }}
  .delta {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 20px; font-weight: 500;
  }}
  .delta.fall {{ color: var(--fault); }}
  .delta.rise {{ color: var(--trace); }}

  .reading-nums {{
    display: flex; gap: 34px; flex-wrap: wrap;
    margin: 16px 0 14px; padding-top: 14px;
    border-top: 1px solid var(--rule);
    font-family: 'IBM Plex Mono', monospace;
  }}
  .reading-nums .k {{
    display: block; font-size: 10px; letter-spacing: .14em;
    text-transform: uppercase; color: var(--ink-dim); margin-bottom: 3px;
  }}
  .reading-nums .v {{ font-size: 16px; }}

  .reading-note {{ margin: 0 0 6px; }}
  .reading-ctx  {{ margin: 0; color: var(--ink-dim); font-size: 14px; }}

  /* ---------- Normal list ---------- */
  ul.normals {{ list-style: none; margin: 0; padding: 0; }}
  ul.normals li {{
    display: grid;
    grid-template-columns: 1fr auto auto;
    gap: 24px;
    padding: 13px 0;
    border-bottom: 1px solid var(--rule);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 13.5px;
  }}
  ul.normals li:last-child {{ border-bottom: 0; }}
  .n-name  {{ font-family: 'Inter', sans-serif; }}
  .n-val   {{ color: var(--ink); }}
  .n-delta {{ color: var(--ink-dim); min-width: 62px; text-align: right; }}

  /* ---------- Correlated ---------- */
  .correlate p {{
    margin: 0 0 12px;
    padding-left: 20px;
    border-left: 2px solid var(--trace);
    max-width: 74ch;
  }}
  .correlate p:last-child {{ margin-bottom: 0; }}

  /* ---------- Traces ---------- */
  .traces {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 1px;
    background: var(--rule);
    border: 1px solid var(--rule);
    border-radius: 3px;
    overflow: hidden;
  }}
  .trace {{ background: var(--panel); padding: 20px 20px 12px; }}
  .trace-top {{
    display: flex; justify-content: space-between; align-items: baseline;
    margin-bottom: 14px;
  }}
  .trace-name {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px; letter-spacing: .14em; text-transform: uppercase;
    color: var(--ink-dim);
  }}
  .trace-now {{ font-family: 'IBM Plex Mono', monospace; font-size: 15px; }}
  .trace.flagged .trace-now {{ color: var(--fault); }}
  .trace svg {{ display: block; width: 100%; height: 78px; overflow: visible; }}
  .trace-foot {{
    display: flex; justify-content: space-between;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10px; color: var(--ink-dim);
    margin-top: 8px; letter-spacing: .1em;
  }}

  .path {{ stroke-dasharray: 1000; stroke-dashoffset: 1000; animation: draw 1.4s ease-out forwards .3s; }}
  @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}

  footer {{
    padding: 34px 0;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px; letter-spacing: .12em;
    color: var(--ink-dim);
    display: flex; justify-content: space-between; flex-wrap: wrap; gap: 12px;
  }}

  @media (max-width: 640px) {{
    header {{ grid-template-columns: 1fr; padding-top: 40px; }}
    .reading-nums {{ gap: 22px; }}
  }}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; transition: none !important; }}
    .path {{ stroke-dashoffset: 0; }}
    .reading {{ opacity: 1; transform: none; }}
  }}
</style>
</head>
<body>
<div class="wrap">

  <header>
    <div>
      <p class="eyebrow">Automated metric surveillance</p>
      <h1>Anomaly <em>Agent</em></h1>
    </div>
    <div class="lamp {status_class}">
      <span class="dot"></span><span>{status_word}</span>
    </div>
  </header>

  <div class="meta">
    <div>Reading date <b>{date.strftime('%d %b %Y')}</b></div>
    <div>Baseline <b>{window}-day mean</b></div>
    <div>Flagged <b>{len(anomalies)} of {len(results)}</b></div>
    <div>Critical <b>{critical}</b></div>
  </div>

  <section class="panel">
    <h2 class="panel-title">Out of range</h2>
    {anomaly_rows if anomaly_rows else '<p style="color:var(--ink-dim)">Every metric sat inside its expected band today.</p>'}
  </section>
{insight_html}
  <section class="panel">
    <h2 class="panel-title">Within range</h2>
    <ul class="normals">{normal_rows}</ul>
  </section>

  <section class="panel" style="border-bottom:0">
    <h2 class="panel-title">30-day traces</h2>
    <div class="traces" id="traces"></div>
  </section>

  <footer>
    <span>Generated {generated}</span>
    <span>Reading {len(dates)} sessions · window {window}d</span>
  </footer>

</div>

<script>
const DATA = {json.dumps(chart_data)};
const DATES = {json.dumps(dates)};

function fmtVal(v, isRate) {{
  if (isRate) return (v * 100).toFixed(2) + '%';
  if (v >= 1000) return v.toLocaleString(undefined, {{maximumFractionDigits: 0}});
  return v.toFixed(0);
}}

function trace(key, d) {{
  const W = 300, H = 78, P = 4;
  const vals = d.series;
  const all = vals.concat([d.baseline]);
  const min = Math.min(...all), max = Math.max(...all);
  const span = (max - min) || 1;

  const x = i => P + (i / (vals.length - 1)) * (W - P * 2);
  const y = v => H - P - ((v - min) / span) * (H - P * 2);

  const path = vals.map((v, i) => (i ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(v).toFixed(1)).join(' ');
  const area = path + ` L ${{x(vals.length - 1).toFixed(1)}} ${{H}} L ${{x(0).toFixed(1)}} ${{H}} Z`;
  const by = y(d.baseline).toFixed(1);
  const last = vals[vals.length - 1];
  const col = d.anomaly ? 'var(--fault)' : 'var(--trace)';

  return `
  <div class="trace ${{d.anomaly ? 'flagged' : ''}}">
    <div class="trace-top">
      <span class="trace-name">${{d.label}}</span>
      <span class="trace-now">${{fmtVal(last, d.isRate)}}</span>
    </div>
    <svg viewBox="0 0 ${{W}} ${{H}}" preserveAspectRatio="none" role="img" aria-label="${{d.label}} trend">
      <defs>
        <linearGradient id="g-${{key}}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%"   stop-color="${{col}}" stop-opacity=".18"/>
          <stop offset="100%" stop-color="${{col}}" stop-opacity="0"/>
        </linearGradient>
      </defs>
      <path d="${{area}}" fill="url(#g-${{key}})"/>
      <line x1="0" y1="${{by}}" x2="${{W}}" y2="${{by}}"
            stroke="var(--ink-dim)" stroke-width="1" stroke-dasharray="3 4" opacity=".55"/>
      <path class="path" d="${{path}}" fill="none" stroke="${{col}}"
            stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"/>
      <circle cx="${{x(vals.length - 1).toFixed(1)}}" cy="${{y(last).toFixed(1)}}" r="3" fill="${{col}}"/>
    </svg>
    <div class="trace-foot">
      <span>${{DATES[0]}}</span>
      <span>baseline ${{fmtVal(d.baseline, d.isRate)}}</span>
      <span>${{DATES[DATES.length - 1]}}</span>
    </div>
  </div>`;
}}

document.getElementById('traces').innerHTML =
  Object.entries(DATA).map(([k, d]) => trace(k, d)).join('');
</script>
</body>
</html>"""


def main():
    window = 14
    df = load_data("business_data.xlsx")
    df = clean_data(df)
    date, baseline = calculate_baseline(df, window=window)
    results = detect_anomalies(baseline)

    html = build_html(date, df, results, window)

    with open("dashboard.html", "w", encoding="utf-8") as f:
        f.write(html)

    flagged = sum(1 for r in results if r["is_anomaly"])
    print(f"\nDashboard written to dashboard.html ({flagged} metric(s) flagged).")
    print("Open it in your browser to view.")


if __name__ == "__main__":
    main()
