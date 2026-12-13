#!/usr/bin/env python3
import os
import sys
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from datetime import datetime
from dotenv import load_dotenv

# Load environment
env_path = '/home/upc/globalcareer-worktree/src/apps/GlobalCareer-AI-Engine/.env'
load_dotenv(env_path)

GMAIL_SMTP_USER = os.environ.get('GMAIL_SMTP_USER', 'depradeep64@gmail.com')
GMAIL_SMTP_HOST = os.environ.get('GMAIL_SMTP_HOST', 'smtp.gmail.com')
GMAIL_SMTP_PASSWORD = os.environ.get('GMAIL_SMTP_PASSWORD', '').replace(' ', '')
TARGET_EMAIL = os.environ.get('TARGET_EMAIL', 'pradeep.thallapelly369@outlook.com')
CANDIDATE_PHONE = os.environ.get('CANDIDATE_PHONE', '')

RESUME_PATH = '/home/upc/Documents/Resumes/Pradeep_Thallapelly_Resume_6Y_BI_Data_Engineer.pdf'

RECIPIENT_TO = 'bharti.kushwah@autovyn.in'
RECIPIENTS_CC = ['hr@autovyn.in', 'pradeep.thallapelly369@outlook.com']

SUBJECT = 'Application: Qlik Sense Developer — Pradeep Thallapelly (6+ YoE | Qlik Sense Enterprise, Data Modeling & ETL)'

BODY_TEXT = f"""Dear Bharti Kushwah & AUTOVYN Hiring Team,

I hope this email finds you well.

I came across your LinkedIn opening for the Qlik Sense Developer (Remote | Night Shift) position at AUTOVYN and am writing to express my strong interest in the role.

With over 6+ years of enterprise experience as a Senior BI Developer and Technical Lead, my expertise aligns directly with your technical stack and delivery requirements:

• Qlik Sense Enterprise & Architecture: Extensive experience in end-to-end dashboard development, Qlik load scripts, multi-tier QVD architecture, and incremental loading strategies.
• Data Modeling & Complex Calculations: Proficient in Star and Snowflake schemas, advanced Set Analysis, complex expressions, dynamic KPIs, and Section Access data security.
• Data Integration & Optimization: Hands-on expertise in SQL, ETL/ELT pipelines, cross-source data integration, and Qlik performance tuning & query optimization (achieved ~30% performance boost across banking/enterprise analytics apps).
• Cloud & Modern Ecosystem: Experienced working with AWS cloud environments, multiple disparate data sources, and automated data pipelines.
• Remote & Shift Availability: Experienced working across distributed international teams and fully comfortable with remote delivery and night shift hours.

I have attached my updated resume (Pradeep_Thallapelly_Resume_6Y_BI_Data_Engineer.pdf) for your detailed review.

I would welcome the opportunity to connect for a brief 10–15 minute conversation to discuss how I can contribute to AUTOVYN's BI and analytics goals.

Best regards,
Pradeep Thallapelly
Senior BI Developer | Data Engineer | Technical Lead
📱 {CANDIDATE_PHONE}
📧 pradeep.thallapelly369@outlook.com
🔗 LinkedIn: https://linkedin.com/in/pradeep-thallapelly-890b17312
🐙 GitHub: https://github.com/pradeepthallapelly369
"""

HTML_BODY = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
</head>
<body style="font-family: 'Segoe UI', Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #1e293b;">
    <p>Dear Bharti Kushwah &amp; AUTOVYN Hiring Team,</p>
    
    <p>I hope this email finds you well.</p>
    
    <p>I came across your LinkedIn opening for the <strong>Qlik Sense Developer (Remote | Night Shift)</strong> position at <strong>AUTOVYN</strong> and am writing to express my strong interest in the role.</p>
    
    <p>With over <strong>6+ years</strong> of enterprise experience as a Senior BI Developer and Technical Lead, my expertise aligns directly with your technical stack and delivery requirements:</p>
    
    <ul style="padding-left: 20px;">
        <li><strong>Qlik Sense Enterprise &amp; Architecture:</strong> Extensive experience in end-to-end dashboard development, Qlik load scripts, multi-tier QVD architecture, and incremental loading strategies.</li>
        <li><strong>Data Modeling &amp; Complex Calculations:</strong> Proficient in Star and Snowflake schemas, advanced Set Analysis, complex expressions, dynamic KPIs, and Section Access data security.</li>
        <li><strong>Data Integration &amp; Optimization:</strong> Hands-on expertise in SQL, ETL/ELT pipelines, cross-source data integration, and Qlik performance tuning &amp; query optimization (achieved ~30% performance boost across banking/enterprise analytics apps).</li>
        <li><strong>Cloud &amp; Modern Ecosystem:</strong> Experienced working with AWS cloud environments, multiple disparate data sources, and automated data pipelines.</li>
        <li><strong>Remote &amp; Shift Availability:</strong> Experienced working across distributed international teams and fully comfortable with remote delivery and night shift hours.</li>
    </ul>
    
    <p>I have attached my updated resume (<strong>Pradeep_Thallapelly_Resume_6Y_BI_Data_Engineer.pdf</strong>) for your detailed review.</p>
    
    <p>I would welcome the opportunity to connect for a brief 10–15 minute conversation to discuss how I can contribute to AUTOVYN's BI and analytics goals.</p>
    
    <p style="margin-top: 25px;">
        Best regards,<br>
        <strong>Pradeep Thallapelly</strong><br>
        <span style="color: #64748b;">Senior BI Developer | Data Engineer | Technical Lead</span><br>
        📱 {CANDIDATE_PHONE}<br>
        📧 <a href="mailto:pradeep.thallapelly369@outlook.com" style="color: #2563eb;">pradeep.thallapelly369@outlook.com</a><br>
        🔗 LinkedIn: <a href="https://linkedin.com/in/pradeep-thallapelly-890b17312" style="color: #2563eb;">linkedin.com/in/pradeep-thallapelly-890b17312</a><br>
        🐙 GitHub: <a href="https://github.com/pradeepthallapelly369" style="color: #2563eb;">github.com/pradeepthallapelly369</a>
    </p>
</body>
</html>
"""

def send_email(to_email=RECIPIENT_TO, cc_list=RECIPIENTS_CC, dry_run=False):
    msg = MIMEMultipart('mixed')
    msg['Subject'] = SUBJECT
    msg['From'] = f'Pradeep Thallapelly <{GMAIL_SMTP_USER}>'
    msg['Reply-To'] = TARGET_EMAIL
    msg['To'] = to_email
    if cc_list:
        msg['Cc'] = ', '.join(cc_list)

    # Attach alternative (text & html)
    alt_part = MIMEMultipart('alternative')
    alt_part.attach(MIMEText(BODY_TEXT, 'plain', 'utf-8'))
    alt_part.attach(MIMEText(HTML_BODY, 'html', 'utf-8'))
    msg.attach(alt_part)

    # Attach Resume PDF
    if os.path.exists(RESUME_PATH):
        with open(RESUME_PATH, 'rb') as f:
            pdf_part = MIMEApplication(f.read(), _subtype='pdf')
            pdf_part.add_header('Content-Disposition', 'attachment', filename=os.path.basename(RESUME_PATH))
            msg.attach(pdf_part)
        print(f'📎 Attached resume: {RESUME_PATH}')
    else:
        print(f'⚠️ Warning: Resume not found at {RESUME_PATH}')

    all_recipients = [to_email] + [c for c in cc_list if c and c.lower() != to_email.lower()]

    if dry_run:
        print('\n=== [DRY RUN] EMAIL DETAILS ===')
        print(f'From: {msg["From"]}')
        print(f'Reply-To: {msg["Reply-To"]}')
        print(f'To: {msg["To"]}')
        print(f'Cc: {msg["Cc"]}')
        print(f'Subject: {msg["Subject"]}')
        print(f'All Envelope Recipients: {all_recipients}')
        print('\n[DRY RUN] Complete. No email sent.')
        return True

    print(f'Sending email via {GMAIL_SMTP_HOST}:587 to {to_email} (CC: {cc_list})...')
    try:
        with smtplib.SMTP(GMAIL_SMTP_HOST, 587, timeout=30) as s:
            s.starttls(context=ssl.create_default_context())
            s.login(GMAIL_SMTP_USER, GMAIL_SMTP_PASSWORD)
            s.send_message(msg, from_addr=GMAIL_SMTP_USER, to_addrs=all_recipients)
        print('✅ Email sent successfully!')
        return True
    except Exception as e:
        print(f'❌ Error sending email: {e}')
        return False

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'dry-run'
    if mode == '--send':
        send_email(dry_run=False)
    elif mode == '--test':
        send_email(to_email=TARGET_EMAIL, cc_list=[], dry_run=False)
    else:
        send_email(dry_run=True)
