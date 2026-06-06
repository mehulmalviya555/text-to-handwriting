import json
import time
import os

CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'config.json')

def load_config(config_path=CONFIG_PATH):
    with open(config_path, 'r') as f:
        return json.load(f)

def distribute_updates(recipient_emails, config_path=CONFIG_PATH):
    config = load_config(config_path)
    smtp_accounts = config.get("smtp_accounts", [])

    if not smtp_accounts:
        print("No SMTP accounts configured.")
        return

    # Map emails to SMTP accounts using round-robin distribution
    num_accounts = len(smtp_accounts)

    for i, email in enumerate(recipient_emails):
        account = smtp_accounts[i % num_accounts]

        # Simulate sending email
        print(f"[{time.strftime('%X')}] Sending update to {email} via {account['username']}")

        # Standard 60-second processing delay between execution cycles to prevent server timeout errors
        # (We only wait if there are more emails to process)
        if i < len(recipient_emails) - 1:
            print("Waiting 60 seconds before next execution cycle...")
            time.sleep(60)

if __name__ == '__main__':
    # Simple test for manual execution
    from db import get_recipient_emails
    emails = get_recipient_emails()
    distribute_updates(emails)
