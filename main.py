"""
AI Anomaly Agent — Complete Pipeline
  1. Reads and cleans the Excel data
  2. Detects anomalies with severity levels
  3. Generates a business-friendly summary
  4. Sends an email alert if anomalies are found

Usage:
  python main.py                          (uses default recipient)
  python main.py manager@company.com      (sends to specific email)
"""

import sys
from data_reader import load_data, clean_data
from anomaly_detector import calculate_baseline, detect_anomalies, print_detection_report
from summarizer import generate_summary
from email_sender import send_alert


def run_agent(file_path="business_data.xlsx", recipient=None):
    """Run the full anomaly detection pipeline."""

    print("\nAI Anomaly Agent Starting...\n")

    # Step 1: Load and clean data
    print("Step 1: Loading data...")
    df = load_data(file_path)
    df = clean_data(df)

    # Step 2: Detect anomalies
    print("\nStep 2: Detecting anomalies...\n")
    date, baseline = calculate_baseline(df, window=14)
    results = detect_anomalies(baseline)

    # Step 3: Print technical report
    print_detection_report(date, results)

    # Step 4: Generate and print business summary
    print("\nStep 3: Generating business summary...\n")
    summary = generate_summary(date, results)
    print(summary)

    # Step 5: Send email alert
    anomalies = [r for r in results if r["is_anomaly"]]
    print("\nStep 4: Checking email alerts...\n")
    send_alert(date, anomalies, summary, recipient)

    return date, results, anomalies, summary


if __name__ == "__main__":
    # Check if email was passed from terminal
    recipient = sys.argv[1] if len(sys.argv) > 1 else None

    if recipient:
        print(f"Recipient set from terminal: {recipient}")

    run_agent(recipient=recipient)
