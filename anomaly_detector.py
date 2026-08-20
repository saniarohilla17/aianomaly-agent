"""
Day 2 - Step 1: Anomaly Detector
- Assigns severity levels: LOW, MEDIUM, HIGH, CRITICAL
- Uses both percentage change and standard deviation
- Tracks whether the metric went up or down
- Provides context about how unusual the change really is
"""

from data_reader import load_data, clean_data, get_metric_columns
import pandas as pd


# --- Severity thresholds ---
SEVERITY_LEVELS = {
    "LOW":      {"min_pct": 10, "min_std": 1.5},
    "MEDIUM":   {"min_pct": 20, "min_std": 2.0},
    "HIGH":     {"min_pct": 35, "min_std": 2.5},
    "CRITICAL": {"min_pct": 50, "min_std": 3.0},
}


def calculate_baseline(df: pd.DataFrame, window: int = 14) -> dict:
    """Calculate baseline stats for each metric using recent history."""
    metrics = get_metric_columns()
    history = df.iloc[-(window + 1):-1]
    latest = df.iloc[-1]

    baseline = {}
    for col in metrics:
        baseline[col] = {
            "current_value": latest[col],
            "baseline_avg": history[col].mean(),
            "baseline_std": history[col].std(),
            "baseline_min": history[col].min(),
            "baseline_max": history[col].max(),
        }

    return latest["Date"], baseline


def get_severity(pct_change: float, std_away: float) -> str:
    """Determine severity based on percentage change and standard deviations away."""
    abs_pct = abs(pct_change)
    abs_std = abs(std_away)

    # Check from highest to lowest
    if abs_pct >= SEVERITY_LEVELS["CRITICAL"]["min_pct"] or abs_std >= SEVERITY_LEVELS["CRITICAL"]["min_std"]:
        return "CRITICAL"
    elif abs_pct >= SEVERITY_LEVELS["HIGH"]["min_pct"] or abs_std >= SEVERITY_LEVELS["HIGH"]["min_std"]:
        return "HIGH"
    elif abs_pct >= SEVERITY_LEVELS["MEDIUM"]["min_pct"] or abs_std >= SEVERITY_LEVELS["MEDIUM"]["min_std"]:
        return "MEDIUM"
    elif abs_pct >= SEVERITY_LEVELS["LOW"]["min_pct"] or abs_std >= SEVERITY_LEVELS["LOW"]["min_std"]:
        return "LOW"
    else:
        return "NORMAL"


def detect_anomalies(baseline: dict) -> list:
    """
    Analyze each metric and return detailed anomaly results
    with severity levels and context.
    """
    results = []

    for metric, values in baseline.items():
        current = values["current_value"]
        avg = values["baseline_avg"]
        std = values["baseline_std"]

        # Percentage change
        if avg != 0:
            pct_change = ((current - avg) / avg) * 100
        else:
            pct_change = 0

        # How many standard deviations away
        if std > 0:
            std_away = (current - avg) / std
        else:
            std_away = 0

        # Direction
        if pct_change > 0:
            direction = "UP"
        elif pct_change < 0:
            direction = "DOWN"
        else:
            direction = "FLAT"

        # Severity
        severity = get_severity(pct_change, std_away)

        results.append({
            "metric": metric,
            "current_value": round(current, 4),
            "baseline_avg": round(avg, 4),
            "pct_change": round(pct_change, 2),
            "std_away": round(std_away, 2),
            "direction": direction,
            "severity": severity,
            "is_anomaly": severity != "NORMAL",
        })

    return results


def print_detection_report(date, results: list):
    """Print a detailed detection report with severity levels."""

    print("=" * 70)
    print(f"  ANOMALY DETECTION REPORT — {date.strftime('%B %d, %Y')}")
    print("=" * 70)

    anomalies = [r for r in results if r["is_anomaly"]]
    normal = [r for r in results if not r["is_anomaly"]]

    # Sort anomalies by severity (CRITICAL first)
    severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    anomalies.sort(key=lambda x: severity_order.get(x["severity"], 99))

    if anomalies:
        print(f"\n  ANOMALIES DETECTED: {len(anomalies)}")
        print("-" * 70)
        for r in anomalies:
            arrow = "▲" if r["direction"] == "UP" else "▼"
            print(f"  [{r['severity']:<8}] {arrow} {r['metric']:<20} "
                  f"Change: {r['pct_change']:>+7.1f}%  "
                  f"({r['std_away']:>+5.1f} std)")
            print(f"  {'':>12} Current: {r['current_value']:>10,.4f}  "
                  f"Avg: {r['baseline_avg']:>10,.4f}")
            print()
    else:
        print("\n  All metrics within normal range.")

    if normal:
        print(f"  NORMAL METRICS: {len(normal)}")
        print("-" * 70)
        for r in normal:
            arrow = "▲" if r["direction"] == "UP" else "▼" if r["direction"] == "DOWN" else "—"
            print(f"  [NORMAL  ] {arrow} {r['metric']:<20} "
                  f"Change: {r['pct_change']:>+7.1f}%")

    print("\n" + "=" * 70)


# --- Test it ---
if __name__ == "__main__":
    file_path = "business_data.xlsx"

    df = load_data(file_path)
    df = clean_data(df)

    date, baseline = calculate_baseline(df, window=14)
    results = detect_anomalies(baseline)

    print_detection_report(date, results)
