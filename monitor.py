import re
import smtplib
from email.mime.text import MIMEText
from playwright.sync_api import sync_playwright

URL = "https://www.chronogolf.ca/fr/club/club-de-golf-lachute-quebec-lachute"

TARGET_DATE = "2026-05-30"
START_TIME = "11:00"
END_TIME = "12:30"

TO_EMAIL = "chipsandpops@gmail.com"

SMTP_EMAIL = "golfalertbot@gmail.com"

# IMPORTANT: sera ajouté plus tard via GitHub Secrets
SMTP_PASSWORD = ""

already_alerted = False


def send_email(msg_text):
    msg = MIMEText(msg_text)
    msg["Subject"] = "⛳ Tee time disponible"
    msg["From"] = SMTP_EMAIL
    msg["To"] = TO_EMAIL

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SMTP_EMAIL, SMTP_PASSWORD)
        server.send_message(msg)


def check():
    global already_alerted

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.goto(URL)
        page.wait_for_timeout(8000)

        html = page.content()

        times = re.findall(r"([01]?\d:[0-5]\d)", html)

        valid = [t for t in times if START_TIME <= t <= END_TIME]

        browser.close()

        if valid and not already_alerted:
            already_alerted = True
            send_email(f"Tee times disponibles: {valid}\n{URL}")
            print("EMAIL SENT")


if __name__ == "__main__":
    check()
