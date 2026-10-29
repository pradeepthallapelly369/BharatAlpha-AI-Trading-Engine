#!/usr/bin/env python3
import os
import sys
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from dotenv import dotenv_values

def dispatch_email():
    cfg = dotenv_values("/home/upc/every_thing_claude/src/apps/GlobalCareer-AI-Engine/.env")
    user = cfg.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
    pwd_raw = cfg.get("SMTP_APP_PASSWORD") or cfg.get("GMAIL_SMTP_PASSWORD") or ""
    pwd = pwd_raw.strip().replace(" ", "").replace('"', '').replace("'", "")
    target = cfg.get("TARGET_EMAIL", "pradeep.thallapelly369@outlook.com")

    pdf_path = "/home/upc/every_thing_claude/docs/Shaadi_Autonomous_AI_Engine_Master_Guide.pdf"
    html_path = "/home/upc/every_thing_claude/docs/Shaadi_Autonomous_AI_Engine_Master_Guide.html"

    now_str = datetime.now().strftime("%B %d, %Y - %I:%M %p IST")
    subject = f"💍 Shaadi.com Autonomous AI Outreach Engine — Master Manual & Visual Architecture Report ({now_str})"

    msg = MIMEMultipart("mixed")
    msg["Subject"] = subject
    msg["From"] = f"Shaadi AI Intelligence Engine <{user}>"
    msg["To"] = target

    body_html = f"""<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #f1f5f9; padding: 20px; }}
        .container {{ max-width: 650px; margin: 0 auto; background: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 15px rgba(0,0,0,0.08); border: 1px solid #e2e8f0; }}
        .header {{ background: linear-gradient(135deg, #1e3a8a 0%, #4338ca 100%); padding: 30px 25px; color: #ffffff; }}
        .header h1 {{ margin: 0 0 8px 0; font-size: 22px; font-weight: 700; }}
        .header p {{ margin: 0; font-size: 14px; opacity: 0.9; }}
        .content {{ padding: 25px; color: #334155; line-height: 1.6; font-size: 14px; }}
        .card {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 15px; margin: 15px 0; }}
        .badge {{ display: inline-block; padding: 3px 8px; font-size: 11px; font-weight: bold; border-radius: 4px; }}
        .badge-green {{ background: #dcfce7; color: #15803d; }}
        .badge-blue {{ background: #e0f2fe; color: #0369a1; }}
        .badge-purple {{ background: #f3e8ff; color: #7e22ce; }}
        ul {{ margin: 8px 0 15px 20px; padding: 0; }}
        li {{ margin-bottom: 6px; }}
        .footer {{ background: #f8fafc; padding: 18px 25px; text-align: center; font-size: 12px; color: #64748b; border-top: 1px solid #e2e8f0; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>💍 Shaadi.com Autonomous AI Engine</h1>
            <p>Master Architecture, Astrological Intelligence &amp; 24/7 Resilience Report</p>
        </div>
        <div class="content">
            <p>Hello Pradeep,</p>
            <p>
                Attached is the complete <strong>Master Architecture &amp; Operations Documentation</strong> for your autonomous matrimonial outreach engine.
            </p>
            
            <div class="card">
                <strong style="color: #1e3a8a;">🚀 Key System Highlights Delivered:</strong>
                <ul>
                    <li><span class="badge badge-blue">Medallion Lakehouse</span> Bronze &rarr; Silver &rarr; Gold Parquet storage with real-time multi-slicer HTML dashboard.</li>
                    <li><span class="badge badge-purple">NASA Swiss Ephemeris</span> Precise astrological verification: <strong>Uttara Bhadrapada (Pisces / Meena)</strong>, Non-Manglik, and 36-Guna Ashtakoota compatibility scoring.</li>
                    <li><span class="badge badge-green">Dual-Redundant 24/7 Resilience</span> Local Linux <code>@reboot</code> recovery rig paired with GitHub Actions cloud autopilot.</li>
                    <li><strong>5-Batch Daily Schedule:</strong> 200 tailored connection requests throttled across 12:00 AM, 7:30 AM, 11:30 AM, 3:30 PM (Special Affluent / Single Daughter), and 7:30 PM.</li>
                    <li><strong>High-EQ Dual Hook:</strong> Balancing Vedic astrological synergy with modern progressive anchors to defeat the 3-second swipe reject.</li>
                </ul>
            </div>

            <p>
                <strong>📎 Attachments Included:</strong>
                <ol>
                    <li><code>Shaadi_Autonomous_AI_Engine_Master_Guide.pdf</code> (Full 5-page color report with high-res pipeline diagrams, data tables, and operational playbook).</li>
                    <li><code>Shaadi_Autonomous_AI_Engine_Master_Guide.html</code> (Self-contained, responsive offline guide with embedded visual charts).</li>
                </ol>
            </p>

            <p style="margin-top: 20px;">
                Both documents are permanently stored in your local <code>~/Documents</code> folder and synchronized in your private GitHub repository: <code>github.com/pradeepthallapelly369/GlobalCareer-AI-Engine</code>.
            </p>
        </div>
        <div class="footer">
            Candidate: Pradeep Thallapelly | Senior Data Engineer &amp; BI Technical Lead<br/>
            Dispatched autonomously at {now_str}
        </div>
    </div>
</body>
</html>
"""

    msg.attach(MIMEText(body_html, "html"))

    # Attach PDF
    if os.path.exists(pdf_path):
        with open(pdf_path, "rb") as f:
            part = MIMEBase("application", "pdf")
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f'attachment; filename="{os.path.basename(pdf_path)}"')
            msg.attach(part)
            print(f"📎 Attached PDF: {os.path.basename(pdf_path)} ({os.path.getsize(pdf_path)} bytes)")

    # Attach HTML
    if os.path.exists(html_path):
        with open(html_path, "rb") as f:
            part = MIMEBase("text", "html")
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f'attachment; filename="{os.path.basename(html_path)}"')
            msg.attach(part)
            print(f"📎 Attached HTML: {os.path.basename(html_path)} ({os.path.getsize(html_path)} bytes)")

    print(f"Connecting to smtp.gmail.com:587 to send email to {target}...")
    server = smtplib.SMTP("smtp.gmail.com", 587, timeout=30)
    server.starttls()
    server.login(user, pwd)
    server.sendmail(user, [target], msg.as_string())
    server.quit()
    print(f"🎉 SUCCESS: Master Documentation emailed to {target}!")

if __name__ == "__main__":
    dispatch_email()
