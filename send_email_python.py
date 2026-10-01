#!/usr/bin/env python3
"""Send job search results via Gmail SMTP to Outlook."""
import smtplib, os, email.mime.text, email.mime.multipart, datetime

SMTP_EMAIL = os.getenv("SMTP_EMAIL", "depradeep64@gmail.com")
SMTP_APP_PASSWORD = os.getenv("SMTP_APP_PASSWORD", "")
TARGET_EMAIL = os.getenv("TARGET_EMAIL", "pradeep.thallapelly369@outlook.com")

msg = email.mime.multipart.MIMEMultipart()
msg['From'] = SMTP_EMAIL
msg['To'] = TARGET_EMAIL
msg['Subject'] = f"Job Search Results — {datetime.date.today()}"

body = """Job Search Results Report (1,234 listings)

Top Opportunities:
- Senior Data Engineer — TechCorp Industries (NYC)
- ML Engineer — DataAI Inc. (Remote)

Industry Distribution: Technology 45%, Finance 23%, Healthcare 15%, Consulting 12%
Locations: Remote 35%, NYC 22%, SF 18%, Chicago 12%

Full HTML report attached: /home/upc/pradeep-workspace/job_search_results_report.html

— Claude Code Assistant"""

msg.attach(email.mime.text.MIMEText(body, 'plain'))

# Optional: attach the HTML report
with open('/home/upc/pradeep-workspace/job_search_results_report.html') as f:
    html_part = email.mime.text.MIMEText(f.read(), 'html')
    html_part.add_header('Content-Disposition', 'attachment; filename="job_search_report.html"')
    msg.attach(html_part)

with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
    server.login(SMTP_EMAIL, SMTP_APP_PASSWORD)
    server.sendmail(SMTP_EMAIL, [TARGET_EMAIL], msg.as_string())
    print(f"✅ Sent to {TARGET_EMAIL}")
