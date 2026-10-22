import json
import sqlite3
import os

db_path = "/home/upc/every_thing_claude/src/apps/career_hunter/data/recruiter_leads.db"
html_path = "/home/upc/Downloads/Recruiter_Leads_Master.html"

conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cur = conn.cursor()
cur.execute("SELECT * FROM recruiter_leads ORDER BY match_score DESC")
leads = [dict(r) for r in cur.fetchall()]
conn.close()

html = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Recruiter Leads Master - Remote Data Engineering</title>
<style>
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background: #0b132b; color: #f8fafc; padding: 30px; margin: 0; }
.container { max-width: 1100px; margin: 0 auto; background: #1c2541; border-radius: 12px; padding: 30px; box-shadow: 0 10px 25px rgba(0,0,0,0.5); }
h1 { color: #48cae4; margin-top: 0; }
.badge { display: inline-block; padding: 4px 10px; border-radius: 999px; font-weight: bold; font-size: 12px; }
.badge-high { background: #059669; color: #ecfdf5; }
.badge-med { background: #0284c7; color: #f0f9ff; }
.status-tag { padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; text-transform: uppercase; }
.status-collected { background: #3b82f6; color: white; }
.status-sent { background: #10b981; color: white; }
table { width: 100%; border-collapse: collapse; margin-top: 20px; }
th, td { text-align: left; padding: 14px 14px; border-bottom: 1px solid #3a506b; }
th { background: #0b132b; color: #94a3b8; font-size: 12px; text-transform: uppercase; letter-spacing: 0.05em; }
tr:hover { background: #263353; }
a.mail-btn { background: #0284c7; color: #ffffff; text-decoration: none; padding: 6px 12px; border-radius: 6px; font-size: 12px; font-weight: 600; display: inline-block; }
a.mail-btn:hover { background: #0369a1; }
.skills-badge { background: #0b132b; padding: 2px 6px; border-radius: 4px; font-family: monospace; color: #38bdf8; font-size: 12px; }
.info-card { background: #0b132b; border-left: 4px solid #48cae4; padding: 15px 20px; border-radius: 6px; margin-top: 25px; }
</style>
</head>
<body>
<div class="container">
<h1>📬 Recruiter Leads & Direct HR Emails (Remote Data Engineering)</h1>
<p style="color:#94a3b8;">Candidate: <strong>Pradeep Thallapelly</strong> (6.4+ Yrs | Senior Data Engineer & Tech Lead) | Total Leads: <strong>""" + str(len(leads)) + """</strong></p>

<table>
<thead>
<tr>
  <th>#</th>
  <th>Match</th>
  <th>Contact / Recruiter</th>
  <th>Company</th>
  <th>Target Role & Rate</th>
  <th>Direct Email</th>
  <th>Key Skills</th>
  <th>Status</th>
</tr>
</thead>
<tbody>
"""

for i, l in enumerate(leads, 1):
    score = l.get("match_score", 0)
    badge_cls = "badge-high" if score >= 80 else "badge-med"
    status_cls = "status-sent" if l.get("status") == "email_sent" else "status-collected"
    rate = l.get("rate_comp", "Market Rate")
    
    html += f"""<tr>
  <td>{i}</td>
  <td><span class="badge {badge_cls}">{score}%</span></td>
  <td><strong>{l.get('recruiter_name')}</strong><br><small style="color:#94a3b8;">{l.get('recruiter_title', '')}</small></td>
  <td>{l.get('company')}</td>
  <td><strong>{l.get('job_title')}</strong><br><span style="color:#10b981; font-weight:bold; font-size:12px;">{rate}</span></td>
  <td><a class="mail-btn" href="mailto:{l.get('email')}">{l.get('email')}</a></td>
  <td><span class="skills-badge">{l.get('required_skills', '')}</span></td>
  <td><span class="status-tag {status_cls}">{l.get('status')}</span></td>
</tr>
"""

html += """</tbody>
</table>

<div class="info-card">
  <h3 style="margin-top:0; color:#48cae4;">🛡️ Cold Outreach Review Safeguard</h3>
  <p style="margin:0; font-size:13px; line-height:1.6; color:#cbd5e1;">
    All emails are safely kept on <strong>COLLECTED</strong> status. No live recruiter emails will be dispatched until you give your final explicit approval.
    You can inspect the preview email already delivered to your Outlook (<strong>pradeep.thallapelly369@outlook.com</strong>) with your resume (<strong>Pradeep_Thallapelly_Resume_DE.docx</strong>).
  </p>
</div>
</div>
</body>
</html>"""

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)
print(f"Generated {html_path}")
