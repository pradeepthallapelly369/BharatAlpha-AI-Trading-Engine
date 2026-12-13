import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_application():
    smtp_server = "smtp-mail.outlook.com"
    smtp_port = 587
    sender_email = "pradeep.thallapelly369@outlook.com"
    recipient_email = "afraah042@gmail.com"
    cc_email = "pradeep.thallapelly369@outlook.com"

    password = os.environ.get("OUTLOOK_SMTP_PASSWORD")
    if not password:
        print("ERROR: OUTLOOK_SMTP_PASSWORD environment variable is not set.")
        return False

    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Cc"] = cc_email
    msg["Subject"] = "Application for Human Resources Virtual Intern — Pradeep Thallapelly"

    body = """Dear Afraah,

I hope this email finds you well.

I recently came across your posting for the Human Resources Virtual Intern position at The GAO Group – USA & Canada, and I am very interested in joining your team!

I am eager to contribute, highly motivated, and genuinely curious to learn about modern recruitment practices, candidate sourcing, screening, onboarding, and AI-driven HR tools. I am ready to bring my dedication and enthusiasm to support The GAO Group's global team and talent acquisition efforts.

Please find my background and interest aligned with building a strong foundation in HR. I would love the opportunity to discuss how I can add value to your HR team.

Thank you for your time and consideration.

Warm regards,

Pradeep Thallapelly
Email: pradeep.thallapelly369@outlook.com
Remote / Virtual
"""

    msg.attach(MIMEText(body, "plain", "utf-8"))
    recipients = [recipient_email, cc_email]

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, password)
        server.sendmail(sender_email, recipients, msg.as_string())
        server.quit()
        print("✅ Application email successfully sent to afraah042@gmail.com (with CC to pradeep.thallapelly369@outlook.com)!")
        return True
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        return False

if __name__ == "__main__":
    send_application()
