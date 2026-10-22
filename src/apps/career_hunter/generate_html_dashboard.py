import re
import os

md_path = "/home/upc/Downloads/LinkedIn_Remote_Jobs_Matched.md"
html_path = "/home/upc/Downloads/LinkedIn_Remote_Jobs_Matched.html"

with open(md_path, "r", encoding="utf-8") as f:
    lines = f.readlines()

html = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Matched Remote Data Engineer Jobs</title>
<style>
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background: #0f172a; color: #f8fafc; padding: 30px; margin: 0; }
.container { max-width: 1050px; margin: 0 auto; background: #1e293b; border-radius: 12px; padding: 30px; box-shadow: 0 10px 25px rgba(0,0,0,0.5); }
h1 { color: #38bdf8; margin-top: 0; }
.badge { display: inline-block; padding: 4px 10px; border-radius: 999px; font-weight: bold; font-size: 12px; }
.badge-high { background: #059669; color: #ecfdf5; }
.badge-med { background: #0284c7; color: #f0f9ff; }
table { width: 100%; border-collapse: collapse; margin-top: 20px; }
th, td { text-align: left; padding: 12px 14px; border-bottom: 1px solid #334155; }
th { background: #0f172a; color: #94a3b8; font-size: 13px; text-transform: uppercase; letter-spacing: 0.05em; }
tr:hover { background: #334155; }
a.apply-btn { background: #2563eb; color: #ffffff; text-decoration: none; padding: 6px 14px; border-radius: 6px; font-size: 12px; font-weight: 600; display: inline-block; transition: background 0.2s; }
a.apply-btn:hover { background: #1d4ed8; }
.info-box { background: #0f172a; border-left: 4px solid #38bdf8; padding: 15px 20px; border-radius: 6px; margin-top: 30px; }
.code-skill { background: #0f172a; padding: 2px 6px; border-radius: 4px; font-family: monospace; color: #38bdf8; font-size: 12px; }
</style>
</head>
<body>
<div class="container">
<h1>🎯 Remote Data Engineer Job Matches (Last 7 Days)</h1>
<p style="color:#94a3b8;">Candidate: <strong>Pradeep Thallapelly</strong> (6.4+ Yrs | Senior Data Engineer / Technical Lead) | Filter: <strong>Min 40% Match</strong></p>
<table>
<thead>
<tr>
  <th>#</th>
  <th>Match</th>
  <th>Job Title</th>
  <th>Company</th>
  <th>Location</th>
  <th>Skills Matched</th>
  <th>Action</th>
</tr>
</thead>
<tbody>
"""

idx = 1
for line in lines:
    if line.strip().startswith("|") and not line.strip().startswith("| #") and not line.strip().startswith("|---"):
        parts = [p.strip() for p in line.strip().split("|")[1:-1]]
        if len(parts) >= 7:
            num, match, title, company, loc, skills, link = parts[:7]
            title_clean = re.sub(r"\*\*", "", title)
            match_clean = re.sub(r"[\*🔥✅]", "", match).strip()
            skills_clean = skills.replace("`", "")
            url_match = re.search(r"\((https://[^\)]+)\)", link)
            url = url_match.group(1) if url_match else "#"
            
            try:
                score_num = int(match_clean.replace("%", ""))
            except:
                score_num = 50
            badge_class = "badge-high" if score_num >= 60 else "badge-med"
            
            html += f"""<tr>
  <td>{idx}</td>
  <td><span class="badge {badge_class}">{match_clean}</span></td>
  <td><strong>{title_clean}</strong></td>
  <td>{company}</td>
  <td>{loc}</td>
  <td><span class="code-skill">{skills_clean}</span></td>
  <td><a class="apply-btn" href="{url}" target="_blank">Apply Now →</a></td>
</tr>
"""
            idx += 1

html += """</tbody>
</table>

<div class="info-box">
  <h3 style="margin-top:0; color:#38bdf8;">📋 Standard Easy Apply Cheat-Sheet for Pradeep</h3>
  <ul style="line-height:1.8; margin-bottom:0;">
    <li><strong>Full Name:</strong> Pradeep Thallapelly</li>
    <li><strong>Phone:</strong> +91-8886551138 | <strong>Email:</strong> pradeep.thallapelly369@outlook.com</li>
    <li><strong>Location:</strong> Hyderabad, India (Remote Ready / Full US & EU Overlap)</li>
    <li><strong>Notice Period:</strong> Immediate / 15 Days</li>
    <li><strong>Total Relevant Experience:</strong> 6.4 Years</li>
    <li><strong>Core Stack:</strong> SQL (6.4 yrs) | dbt & Databricks (4 yrs) | Snowflake (3.5 yrs) | Qlik Sense & Fabric (6 yrs)</li>
  </ul>
</div>
</div>
</body>
</html>"""

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)
print(f"HTML Dashboard written to {html_path}")
