"""
Day 2 - Step 2: Business Summarizer
- Takes anomaly detection results
- Generates plain English summaries
- Explains what happened, how bad it is, and what it might mean
- Connects related metrics to give cross-metric insights
"""


# --- Metric display names (makes output more readable) ---
METRIC_NAMES = {
    "Revenue": "Revenue",
    "Orders": "Orders",
    "Conversion_Rate": "Conversion rate",
    "Traffic": "Traffic",
    "Cost": "Cost",
    "Refunds": "Refunds",
}

# --- Business context: what does each metric moving up/down mean? ---
METRIC_CONTEXT = {
    "Revenue": {
        "UP": "This could indicate a successful promotion, seasonal demand, or price increase.",
        "DOWN": "This may signal lower demand, pricing issues, or a drop in customer acquisition.",
    },
    "Orders": {
        "UP": "More customers are completing purchases, which is usually a positive sign.",
        "DOWN": "Fewer purchases are being made, which could point to checkout issues or lower demand.",
    },
    "Conversion_Rate": {
        "UP": "A higher share of visitors are buying, suggesting improved targeting or site experience.",
        "DOWN": "Fewer visitors are converting, which may indicate UX problems, pricing friction, or poor traffic quality.",
    },
    "Traffic": {
        "UP": "More visitors are arriving, possibly from a campaign, viral content, or SEO improvement.",
        "DOWN": "Fewer people are visiting, which could mean ad spend was cut, SEO dropped, or a technical issue is blocking access.",
    },
    "Cost": {
        "UP": "Spending increased, possibly due to higher ad bids, new campaigns, or rising supplier costs.",
        "DOWN": "Spending decreased, which could mean campaigns were paused or budgets were reduced.",
    },
    "Refunds": {
        "UP": "More customers are requesting refunds, which could indicate product quality issues or unmet expectations.",
        "DOWN": "Refund volume dropped, which is generally a positive indicator of customer satisfaction.",
    },
}

# --- Cross-metric patterns: when two things move together, what does it mean? ---
CROSS_METRIC_INSIGHTS = [
    {
        "metrics": ("Traffic", "Conversion_Rate"),
        "conditions": ("DOWN", "UP"),
        "insight": "Traffic dropped but conversion rate went up. This often means low-quality traffic was removed, leaving only engaged visitors. Check if any ad campaigns were paused recently.",
    },
    {
        "metrics": ("Traffic", "Conversion_Rate"),
        "conditions": ("UP", "DOWN"),
        "insight": "Traffic increased but conversion rate dropped. This typically means new visitors are not buying, suggesting the traffic source may be low quality or poorly targeted.",
    },
    {
        "metrics": ("Revenue", "Orders"),
        "conditions": ("DOWN", "DOWN"),
        "insight": "Both revenue and orders dropped together. This is a demand-side issue — fewer people are buying overall, not just spending less per order.",
    },
    {
        "metrics": ("Revenue", "Refunds"),
        "conditions": ("DOWN", "UP"),
        "insight": "Revenue is falling while refunds are rising. This is a concerning combination that may indicate product issues driving both lower sales and higher returns.",
    },
    {
        "metrics": ("Cost", "Revenue"),
        "conditions": ("UP", "DOWN"),
        "insight": "Costs went up while revenue went down. This means profitability is being squeezed from both sides. Review recent spending decisions urgently.",
    },
    {
        "metrics": ("Orders", "Refunds"),
        "conditions": ("DOWN", "UP"),
        "insight": "Orders declined while refunds increased. Customers may be dissatisfied, leading to both fewer new purchases and more returns on existing ones.",
    },
]


def describe_change(result: dict) -> str:
    """Create a one-sentence description of a single metric's change."""
    name = METRIC_NAMES.get(result["metric"], result["metric"])
    direction = result["direction"]
    pct = abs(result["pct_change"])
    severity = result["severity"]

    # Choose the right intensity word
    if severity == "CRITICAL":
        intensity = "dramatically"
    elif severity == "HIGH":
        intensity = "significantly"
    elif severity == "MEDIUM":
        intensity = "noticeably"
    else:
        intensity = "slightly"

    # Build the sentence
    if direction == "UP":
        return f"{name} increased {intensity} by {pct:.1f}% compared to the recent average."
    elif direction == "DOWN":
        return f"{name} decreased {intensity} by {pct:.1f}% compared to the recent average."
    else:
        return f"{name} remained stable."


def get_business_context(result: dict) -> str:
    """Get the business explanation for why this change matters."""
    metric = result["metric"]
    direction = result["direction"]

    if metric in METRIC_CONTEXT and direction in METRIC_CONTEXT[metric]:
        return METRIC_CONTEXT[metric][direction]
    return ""


def find_cross_metric_insights(results: list) -> list:
    """Check if any known patterns exist across multiple anomalies."""
    # Build a quick lookup: metric -> direction (only for anomalies)
    anomaly_directions = {}
    for r in results:
        if r["is_anomaly"]:
            anomaly_directions[r["metric"]] = r["direction"]

    found_insights = []
    for pattern in CROSS_METRIC_INSIGHTS:
        metric_a, metric_b = pattern["metrics"]
        expected_a, expected_b = pattern["conditions"]

        if (anomaly_directions.get(metric_a) == expected_a and
                anomaly_directions.get(metric_b) == expected_b):
            found_insights.append(pattern["insight"])

    return found_insights


def generate_summary(date, results: list) -> str:
    """Generate a complete business summary from the detection results."""
    anomalies = [r for r in results if r["is_anomaly"]]
    lines = []

    # --- Header ---
    lines.append(f"BUSINESS SUMMARY — {date.strftime('%B %d, %Y')}")
    lines.append("=" * 60)

    if not anomalies:
        lines.append("\nAll metrics are within normal range today. No action needed.")
        return "\n".join(lines)

    # --- Overview ---
    critical_count = sum(1 for a in anomalies if a["severity"] == "CRITICAL")
    high_count = sum(1 for a in anomalies if a["severity"] == "HIGH")

    if critical_count > 0:
        lines.append(f"\nATTENTION: {critical_count} critical anomaly(s) detected.")
    if high_count > 0:
        lines.append(f"WARNING: {high_count} high-severity anomaly(s) detected.")

    lines.append(f"\n{len(anomalies)} metric(s) showed unusual movement today:\n")

    # --- Individual anomaly descriptions ---
    severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    anomalies.sort(key=lambda x: severity_order.get(x["severity"], 99))

    for i, anomaly in enumerate(anomalies, 1):
        description = describe_change(anomaly)
        context = get_business_context(anomaly)

        lines.append(f"  {i}. [{anomaly['severity']}] {description}")
        if context:
            lines.append(f"     Why it matters: {context}")
        lines.append("")

    # --- Cross-metric insights ---
    insights = find_cross_metric_insights(results)
    if insights:
        lines.append("-" * 60)
        lines.append("CROSS-METRIC INSIGHT:")
        for insight in insights:
            lines.append(f"  → {insight}")
        lines.append("")

    # --- Recommendation ---
    lines.append("-" * 60)
    if critical_count > 0:
        lines.append("RECOMMENDED ACTION: Investigate the critical metrics immediately.")
        lines.append("These changes are far outside normal range and likely need attention today.")
    elif high_count > 0:
        lines.append("RECOMMENDED ACTION: Review the flagged metrics within the next 24 hours.")
    else:
        lines.append("RECOMMENDED ACTION: Monitor these metrics over the next few days.")
        lines.append("The changes are notable but not yet severe.")

    lines.append("\n" + "=" * 60)

    return "\n".join(lines)


# --- Test it ---
if __name__ == "__main__":
    from data_reader import load_data, clean_data
    from anomaly_detector import calculate_baseline, detect_anomalies

    file_path = "business_data.xlsx"

    df = load_data(file_path)
    df = clean_data(df)

    date, baseline = calculate_baseline(df, window=14)
    results = detect_anomalies(baseline)

    summary = generate_summary(date, results)
    print(summary)
