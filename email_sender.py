"""
Day 3: Email Alert Sender
- Takes the business summary and sends it as an email
- Uses Gmail with an App Password (free, no signups needed)
- Only sends when anomalies are actually found
- Supports passing recipient email from terminal

SETUP INSTRUCTIONS:
1. Go to https://myaccount.google.com/apppasswords
2. Select "Mail" and your device
3. Google will give you a 16-character app password
4. Paste that password in the EMAIL_PASSWORD variable below
5. Update EMAIL_FROM with your Gmail address
6. Run: python main.py recipient@example.com
"""

import smtplib
from email.message import EmailMessage
from datetime import datetime


# ============================================================
# UPDATE THESE 2 LINES WITH YOUR OWN DETAILS
# ============================================================
EMAIL_FROM     = "your_email@gmail.com"
EMAIL_PASSWORD = "xxxx xxxx xxxx xxxx"
# ============================================================

# Default recipient (used if no email is passed from terminal)
DEFAULT_EMAIL_TO = "recipient@example.com"


def build_email(date, anomalies: list, summary: str, recipient: str) -> EmailMessage:
    """Build the alert email with subject and body."""

    msg = EmailMessage()

    critical_count = sum(1 for a in anomalies if a["severity"] == "CRITICAL")
    high_count = sum(1 for a in anomalies if a["severity"] == "HIGH")

    if critical_count > 0:
        subject = f"CRITICAL ALERT: {critical_count} critical anomaly(s) detected — {date.strftime('%B %d, %Y')}"
    elif high_count > 0:
        subject = f"WARNING: {high_count} high-severity anomaly(s) — {date.strftime('%B %d, %Y')}"
    else:
        subject = f"Anomaly Report: {len(anomalies)} metric(s) flagged — {date.strftime('%B %d, %Y')}"

    msg["Subject"] = subject
    msg["From"] = EMAIL_FROM
    msg["To"] = recipient

    body = f"""
AI Anomaly Agent — Automated Alert
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

{summary}

---
This is an automated alert from the AI Anomaly Agent.
To stop receiving these alerts, disable the email sender in email_sender.py.
"""

    msg.set_content(body)
    return msg


def send_alert(date, anomalies: list, summary: str, recipient: str = None) -> bool:
    """Send the email alert. Returns True if successful, False if not."""

    # Use default if no recipient passed
    if recipient is None:
        recipient = DEFAULT_EMAIL_TO

    if not anomalies:
        print("No anomalies found. Skipping email alert.")
        return False

    if EMAIL_FROM == "your_email@gmail.com" or EMAIL_PASSWORD == "xxxx xxxx xxxx xxxx":
        print("\n" + "=" * 60)
        print("  EMAIL ALERT — PREVIEW MODE")
        print("  (Email credentials not configured yet)")
        print("=" * 60)
        email = build_email(date, anomalies, summary, recipient)
        print(f"\n  To:      {recipient}")
        print(f"  From:    {EMAIL_FROM}")
        print(f"  Subject: {email['Subject']}")
        print(f"\n  Body preview:")
        print(f"  {summary[:200]}...")
        print("\n" + "=" * 60)
        print("  To send real emails, update EMAIL_FROM and EMAIL_PASSWORD")
        print("  in email_sender.py")
        print("=" * 60)
        return False

    try:
        email = build_email(date, anomalies, summary, recipient)

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_FROM, EMAIL_PASSWORD)
            server.send_message(email)

        print(f"\nEmail alert sent successfully to {recipient}")
        return True

    except smtplib.SMTPAuthenticationError:
        print("\nEmail failed: Authentication error.")
        print("Check your EMAIL_FROM and EMAIL_PASSWORD in email_sender.py.")
        print("Make sure you are using a Gmail App Password, not your regular password.")
        return False

    except Exception as e:
        print(f"\nEmail failed: {e}")
        return False
