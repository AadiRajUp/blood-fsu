import smtplib
import os
from dotenv import load_dotenv
from email.message import EmailMessage

load_dotenv()

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

EMAIL_ADDRESS = os.getenv("GMAIL")
EMAIL_PASSWORD = os.getenv("GOOGLE_APP_PASSWORD")
def initializeServer():
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        raise RuntimeError("GMAIL and GOOGLE_APP_PASSWORD must be configured")
    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()
    server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
    return server

def sendMail():
    server = initializeServer()
    msg = EmailMessage()
    print(msg.keys())
    msg["From"] = EMAIL_ADDRESS
    msg["BCC"] = ["aadityaru6407@gmail.com","ghost.forestman@gmail.com"]
    msg["Subject"] = "Hello tthis is  a test by aadi"
    msg.set_content("this is aadi123")
    try:
        server.send_message(msg)
        server.quit()
        return "SUCCESS YAYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYY"
    except:
        server.quit()
        return "SED WE FAILED"
def sendMailLoop(Emails, Subject, Body):
    server = initializeServer()
    failed_count = 0
    try:
        for email in Emails:
            msg = EmailMessage()
            msg["From"] = EMAIL_ADDRESS
            msg["Subject"] = Subject
            msg.set_content(Body)
            msg["To"] = email
            try:
                server.send_message(msg)
            except (OSError, smtplib.SMTPException):
                failed_count += 1
    finally:
        server.quit()
    return failed_count
