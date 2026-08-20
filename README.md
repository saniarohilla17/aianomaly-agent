# AI Anomaly Agent

An automated monitoring tool that reads business metrics from an Excel file, detects
unusual movement, explains what changed in plain English, and emails an alert when
something needs attention.

Most reporting sits idle until someone opens it. This agent is the other way round —
it checks the numbers and reaches out only when there is something worth knowing.

---

## What it does

Given a spreadsheet of daily business metrics, the agent:

1. Reads and cleans the data
2. Compares today's values against a rolling 14-day baseline
3. Flags anything unusual and grades it `LOW` → `MEDIUM` → `HIGH` → `CRITICAL`
4. Writes a business summary explaining what moved and why it matters
5. Connects related anomalies (traffic falling *while* conversion rises means something
   different than either alone)
6. Emails the summary to whoever needs it
7. Renders a standalone HTML dashboard

Tracked metrics: **Revenue · Orders · Conversion Rate · Traffic · Cost · Refunds**

---

## Example output

```
ANOMALIES DETECTED: 3
──────────────────────────────────────────────────────────
[CRITICAL] ▲ Conversion_Rate    +70.8%   ( +8.4 σ)
[CRITICAL] ▼ Traffic            -59.6%   (-13.0 σ)
[MEDIUM  ] ▼ Refunds            -20.4%   ( -0.4 σ)

CROSS-METRIC INSIGHT
→ Traffic dropped but conversion rate went up. This often means
  low-quality traffic was removed, leaving only engaged visitors.
  Check if any ad campaigns were paused recently.

RECOMMENDED ACTION: Investigate the critical metrics immediately.
```

---

## Setup

Requires Python 3.9 or newer.

```bash
git clone https://github.com/YOUR_USERNAME/ai-anomaly-agent.git
cd ai-anomaly-agent
pip install pandas openpyxl numpy
```

Generate the sample dataset:

```bash
python create_sample_data.py
```

This writes `business_data.xlsx` — 56 days of daily metrics with anomalies planted in
the final three days, so there is always something for the agent to find.

---

## Running it

### Terminal report

```bash
python main.py
```

Prints the full detection report and business summary. Without email credentials
configured, the alert runs in preview mode and shows you what *would* have been sent.

### Send to a specific recipient

Pass the address as an argument — no need to edit any file:

```bash
python main.py manager@company.com
```

To send to several people at once:

```bash
python main.py "manager@company.com, analyst@company.com"
```

With no argument, the agent falls back to `DEFAULT_EMAIL_TO` in `email_sender.py`.

### Visual dashboard

```bash
python generate_dashboard.py
open dashboard.html          # macOS
# start dashboard.html       # Windows
# xdg-open dashboard.html    # Linux
```

Produces a single self-contained HTML file — no server, no build step. Regenerate it
whenever the source data changes.

### Everything at once

```bash
python main.py alerts@company.com && python generate_dashboard.py && open dashboard.html
```

---

## Email configuration

Alerts send through Gmail's SMTP server, which is free and needs no third-party service.

**1.** Enable 2-Step Verification on your Google account.

**2.** Generate an app password at
[myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).
Name it anything; Google returns a 16-character code.

**3.** Open `email_sender.py` and fill in the two fields near the top:

```python
EMAIL_FROM     = "you@gmail.com"
EMAIL_PASSWORD = "abcd efgh ijkl mnop"   # the 16-character app password
```

**4.** Test it by sending to yourself:

```bash
python main.py you@gmail.com
```

> **Before pushing to GitHub**, replace those two values with placeholders. A committed
> app password is a live credential, and scrapers find them within minutes. The included
> `.gitignore` covers `.env` if you prefer to load them from there instead.

An alert is only sent when at least one anomaly is found — a quiet day produces no email.

---

## Project structure

```
ai-anomaly-agent/
├── create_sample_data.py     Generates the demo dataset
├── business_data.xlsx        Input data (Date + 6 metrics)
├── data_reader.py            Loads and cleans the spreadsheet
├── anomaly_detector.py       Baseline comparison and severity grading
├── summarizer.py             Plain-English summaries and cross-metric logic
├── email_sender.py           Gmail SMTP alerting
├── main.py                   Runs the full pipeline
├── generate_dashboard.py     Builds dashboard.html
└── dashboard.html            Generated output
```

Each module runs standalone for testing — `python summarizer.py` executes just that stage.

---

## How detection works

Each metric's latest value is measured against the mean of the previous 14 days, using
two independent tests:

- **Percentage change** — how far the value moved in relative terms
- **Standard deviations (σ)** — how far it moved relative to that metric's own normal volatility

A metric is flagged if *either* test trips. The second test matters because a stable
metric shifting 12% can be more meaningful than a volatile one shifting 30%, and a
percentage threshold alone would miss it.

Thresholds live at the top of `anomaly_detector.py`:

```python
SEVERITY_LEVELS = {
    "LOW":      {"min_pct": 10, "min_std": 1.5},
    "MEDIUM":   {"min_pct": 20, "min_std": 2.0},
    "HIGH":     {"min_pct": 35, "min_std": 2.5},
    "CRITICAL": {"min_pct": 50, "min_std": 3.0},
}
```

These are starting points, not universal constants. A business with volatile daily
traffic will want them raised; a stable subscription business will want them lowered.
Tune against your own data.

---

## Using your own data

Replace `business_data.xlsx` with a file containing a sheet named `Daily_Metrics` and
these columns:

| Column | Type | Notes |
|---|---|---|
| `Date` | date | One row per day |
| `Revenue` | number | |
| `Orders` | integer | |
| `Conversion_Rate` | decimal | `0.035` for 3.5%, not `3.5` |
| `Traffic` | integer | |
| `Cost` | number | |
| `Refunds` | number | |

To track different metrics entirely, edit `get_metric_columns()` in `data_reader.py`
and add matching entries to `METRIC_CONTEXT` in `summarizer.py` so the summaries stay
meaningful.

At least 15 rows are needed before the first useful reading, since the baseline requires
14 days of history.

---

## Notes and limitations

The dashboard is a snapshot, not a live view — it reflects the data as of the last time
you ran `generate_dashboard.py`.

Detection is statistical, not causal. The agent tells you *what* moved and offers a
plausible reading of *why*, but the business explanations are pattern-matched rather
than inferred from your specific context. Treat them as a starting point for
investigation.

Seasonality is not modelled. A retailer with heavy weekend swings will see recurring
weekday flags until the thresholds are tuned or day-of-week baselines are added.

---

## Possible extensions

- Schedule daily runs via cron or Task Scheduler
- Persist alert history to SQLite for trend analysis
- Route alerts to Slack or WhatsApp instead of email
- Add day-of-week baselines to handle seasonality
- Swap the threshold logic for Isolation Forest or Prophet

---

## License

MIT
