import json
import os
import smtplib
import urllib.request
from email.message import EmailMessage

import snowflake.connector

QUERY = """
select container_id, original_destination, recommended_market,
       round(hours_to_spoilage, 1) as hours_to_spoilage,
       round(arbitrage_margin_per_kg, 2) as margin_per_kg
from ATMOSYNC.ANALYTICS.CONTAINER_ARBITRAGE
where is_at_risk
order by margin_per_kg desc
"""


def fetch_alerts():
    conn = snowflake.connector.connect(
        account="vxcofdj-py40601",
        user="DBT_USER",
        password=os.environ["DBT_PASSWORD"],
        role="DBT_ROLE",
        warehouse="ATMOSYNC_WH",
        database="ATMOSYNC",
        schema="ANALYTICS",
    )
    try:
        cur = conn.cursor()
        cur.execute(QUERY)
        return cur.fetchall()
    finally:
        conn.close()


def build_message(rows):
    if not rows:
        return None
    lines = ["AtmoSync alert: containers at risk of spoilage", ""]
    for cid, original, recommended, hours, margin in rows:
        if recommended == "NO VIABLE MARKET":
            lines.append(f"- {cid}: bound for {original}, about {hours} h of shelf life left. "
                         f"No market can be reached in time.")
        elif recommended != original:
            lines.append(f"- {cid}: bound for {original}, about {hours} h of shelf life left. "
                         f"Reroute to {recommended} to gain about Rs {margin} per kg.")
        else:
            lines.append(f"- {cid}: bound for {original}, about {hours} h of shelf life left.")
    return "\n".join(lines)


def send_slack(text):
    url = os.environ["SLACK_WEBHOOK_URL"]
    request = urllib.request.Request(
        url,
        data=json.dumps({"text": text}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    urllib.request.urlopen(request, timeout=15)


def send_email(text):
    msg = EmailMessage()
    msg["Subject"] = "AtmoSync: spoilage arbitrage alert"
    msg["From"] = os.environ["ALERT_EMAIL_FROM"]
    msg["To"] = os.environ["ALERT_EMAIL_TO"]
    msg.set_content(text)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(os.environ["ALERT_EMAIL_FROM"], os.environ["ALERT_EMAIL_PASSWORD"])
        server.send_message(msg)


def main():
    if "DBT_PASSWORD" not in os.environ:
        print("DBT_PASSWORD is not set. Stopping.")
        return
    text = build_message(fetch_alerts())
    if text is None:
        print("No at-risk containers. No alert sent.")
        return
    print(text)
    if os.environ.get("SLACK_WEBHOOK_URL"):
        send_slack(text)
        print("Sent to Slack.")
    if os.environ.get("ALERT_EMAIL_FROM") and os.environ.get("ALERT_EMAIL_TO"):
        send_email(text)
        print("Sent by email.")


if __name__ == "__main__":
    main()