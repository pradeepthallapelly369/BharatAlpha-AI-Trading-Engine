import subprocess
import os

HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Partner Search Executive Intelligence Report</title>
  <style>
    @page {
      size: A4;
      margin: 18mm 16mm 18mm 16mm;
      @bottom-right {
        content: counter(page);
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        font-size: 9pt;
        color: #64748b;
      }
    }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      color: #1e293b;
      line-height: 1.55;
      font-size: 10pt;
      margin: 0;
      padding: 0;
    }
    h1, h2, h3, h4 {
      color: #0f172a;
      font-weight: 700;
      page-break-after: avoid;
    }
    h1 { font-size: 20pt; margin-top: 0; margin-bottom: 8px; color: #0f172a; }
    h2 { font-size: 13pt; margin-top: 22px; margin-bottom: 8px; border-bottom: 1.5px solid #0284c7; padding-bottom: 4px; color: #0369a1; }
    h3 { font-size: 11pt; margin-top: 14px; margin-bottom: 6px; color: #0f172a; }
    p { margin-top: 0; margin-bottom: 8px; text-align: justify; }
    
    /* Cover Page */
    .cover {
      page-break-after: always;
      height: 92vh;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      border: 3px solid #0284c7;
      padding: 35px;
      box-sizing: border-box;
      background: linear-gradient(135deg, #f8fafc 0%, #e0f2fe 100%);
    }
    .cover-badge {
      display: inline-block;
      background: #0284c7;
      color: white;
      font-size: 9pt;
      font-weight: 700;
      padding: 4px 12px;
      border-radius: 4px;
      letter-spacing: 1px;
      text-transform: uppercase;
    }
    .cover-title {
      font-size: 26pt;
      font-weight: 800;
      color: #0c4a6e;
      line-height: 1.15;
      margin-top: 25px;
      margin-bottom: 12px;
    }
    .cover-subtitle {
      font-size: 13pt;
      color: #334155;
      font-weight: 400;
      max-width: 90%;
      line-height: 1.4;
    }
    .cover-meta {
      border-top: 1.5px solid #94a3b8;
      padding-top: 18px;
      font-size: 9.5pt;
      color: #475569;
    }
    .cover-meta table { width: 100%; }
    .cover-meta td { padding: 4px 0; }

    /* Tables */
    table.data-table {
      width: 100%;
      border-collapse: collapse;
      margin: 10px 0 14px 0;
      font-size: 9pt;
    }
    table.data-table th {
      background: #0f172a;
      color: white;
      text-align: left;
      padding: 6px 8px;
      font-weight: 600;
      border: 1px solid #0f172a;
    }
    table.data-table td {
      padding: 5px 8px;
      border: 1px solid #cbd5e1;
      vertical-align: top;
    }
    table.data-table tr:nth-child(even) {
      background: #f8fafc;
    }

    /* Cards & Callouts */
    .metric-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 8px;
      margin: 12px 0 16px 0;
    }
    .metric-card {
      background: #f1f5f9;
      border: 1px solid #cbd5e1;
      border-left: 3.5px solid #0284c7;
      padding: 8px 10px;
      border-radius: 4px;
    }
    .metric-label { font-size: 7.5pt; font-weight: 700; color: #64748b; text-transform: uppercase; }
    .metric-val { font-size: 14pt; font-weight: 800; color: #0f172a; margin: 2px 0; }
    .metric-sub { font-size: 7.5pt; color: #0369a1; font-weight: 600; }

    .callout {
      background: #f0fdf4;
      border-left: 4px solid #16a34a;
      padding: 10px 14px;
      margin: 12px 0;
      border-radius: 0 4px 4px 0;
      font-size: 9.5pt;
    }
    .callout-title { font-weight: 700; color: #15803d; margin-bottom: 3px; }

    .callout-amber {
      background: #fffbeb;
      border-left: 4px solid #d97706;
      padding: 10px 14px;
      margin: 12px 0;
      border-radius: 0 4px 4px 0;
      font-size: 9.5pt;
    }
    .callout-amber .callout-title { color: #b45309; }

    .page-break { page-break-after: always; }
  </style>
</head>
<body>

  <!-- COVER PAGE -->
  <div class="cover">
    <div>
      <span class="cover-badge">Executive Briefing & Intelligence Manual</span>
      <div class="cover-title">PARTNER SEARCH DECISION INTELLIGENCE & ANALYTICS</div>
      <div class="cover-subtitle">
        An Empirical Matrimonial Decision System for Evaluating Response Dynamics, Targeting High-Conversion Segments, and Eliminating Pipeline Bottlenecks.
      </div>
    </div>

    <div>
      <div style="background: white; border: 1px solid #cbd5e1; padding: 16px; border-radius: 6px; margin-bottom: 25px;">
        <div style="font-weight: 700; color: #0369a1; font-size: 11pt; margin-bottom: 6px;">CANDIDATE BASELINE SPECIFICATIONS</div>
        <table style="width: 100%; font-size: 9.5pt;">
          <tr>
            <td><strong>Candidate:</strong> Pradeep Thallapelly</td>
            <td><strong>Profile ID:</strong> MSHj5543545</td>
          </tr>
          <tr>
            <td><strong>Age & Height:</strong> 30 yrs (6'0")</td>
            <td><strong>Profession:</strong> Senior Data Engineer (100% Remote Tech)</td>
          </tr>
          <tr>
            <td><strong>Location:</strong> Hyderabad (Warangal Roots)</td>
            <td><strong>Community:</strong> Goud (Telugu)</td>
          </tr>
          <tr>
            <td><strong>Astrology:</strong> Krittika Nakshatra (33.0 Guna Ceiling)</td>
            <td><strong>Income Bracket:</strong> INR 20 Lakh to 30 Lakh</td>
          </tr>
        </table>
      </div>

      <div class="cover-meta">
        <table>
          <tr>
            <td><strong>Prepared For:</strong> Executive Strategy & Matrimonial Operations</td>
            <td style="text-align: right;"><strong>Date:</strong> November 2026</td>
          </tr>
          <tr>
            <td><strong>Platform:</strong> Shaadi.com Enterprise Decision Architecture</td>
            <td style="text-align: right;"><strong>Version:</strong> 2.4 Enterprise Edition</td>
          </tr>
        </table>
      </div>
    </div>
  </div>

  <!-- PAGE 1: EXECUTIVE OVERVIEW & KPI SCORECARD -->
  <h2>1. Executive Summary & Conversion Scorecard</h2>
  <p>
    This report summarizes the operational and statistical analysis of <strong>5,007 scanned candidate profiles</strong>, <strong>1,270 delivered invitations</strong>, <strong>119 WhatsApp/phone CRM contacts</strong>, and <strong>378 decided responses</strong> on Shaadi.com. It establishes an empirical baseline for your search, identifying high-probability partner characteristics and actionable strategies to accelerate mutual family connections.
  </p>

  <div class="metric-grid">
    <div class="metric-card">
      <div class="metric-label">Profiles Viewed</div>
      <div class="metric-val">5,007</div>
      <div class="metric-sub">100% Scanned Pool</div>
    </div>
    <div class="metric-card">
      <div class="metric-label">Invitations Sent</div>
      <div class="metric-val">1,270</div>
      <div class="metric-sub">25.4% Delivery Ratio</div>
    </div>
    <div class="metric-card">
      <div class="metric-label">Decided Acceptances</div>
      <div class="metric-val">30</div>
      <div class="metric-sub">7.94% Decided Rate</div>
    </div>
    <div class="metric-card">
      <div class="metric-label">Decided Declines</div>
      <div class="metric-val">348</div>
      <div class="metric-sub">92.06% Decided Rate</div>
    </div>
  </div>

  <div class="metric-grid">
    <div class="metric-card">
      <div class="metric-label">Pending Invitations</div>
      <div class="metric-val">892</div>
      <div class="metric-sub">70.24% Inactivity Rate</div>
    </div>
    <div class="metric-card">
      <div class="metric-label">Response Turnaround</div>
      <div class="metric-val">2.4d</div>
      <div class="metric-sub">SLA Benchmark: 2.0d</div>
    </div>
    <div class="metric-card">
      <div class="metric-label">Active Dialogues</div>
      <div class="metric-val">14</div>
      <div class="metric-sub">High-Depth Conversations</div>
    </div>
    <div class="metric-card">
      <div class="metric-label">Family Introductions</div>
      <div class="metric-val">6</div>
      <div class="metric-sub">0.47% End-to-End Yield</div>
    </div>
  </div>

  <h3>The 6-Stage Matrimonial Conversion Funnel</h3>
  <table class="data-table">
    <thead>
      <tr>
        <th>Stage</th>
        <th>Volume</th>
        <th>Stage Conversion</th>
        <th>Drop-Off %</th>
        <th>Strategic Diagnostic</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>1. Profiles Viewed</strong></td>
        <td>5,007</td>
        <td>100.0%</td>
        <td>—</td>
        <td>Broad candidate discovery pool via automated beacons.</td>
      </tr>
      <tr>
        <td><strong>2. Invitations Sent</strong></td>
        <td>1,270</td>
        <td>25.4%</td>
        <td>74.6%</td>
        <td>Selective filtration based on age, education, and astrology.</td>
      </tr>
      <tr>
        <td><strong>3. Accepted / Warm</strong></td>
        <td>30</td>
        <td>2.36%</td>
        <td>97.6%</td>
        <td><strong>CRITICAL BOTTLENECK:</strong> Large drop due to parental inertia and unread requests.</td>
      </tr>
      <tr>
        <td><strong>4. Conversations Started</strong></td>
        <td>77</td>
        <td>256.7%</td>
        <td>—</td>
        <td>Multi-channel lift via WhatsApp direct phone directory engagement.</td>
      </tr>
      <tr>
        <td><strong>5. Meaningful Dialogues</strong></td>
        <td>14</td>
        <td>18.2%</td>
        <td>81.8%</td>
        <td>Mutual alignment on career vision, remote lifestyle, and family values.</td>
      </tr>
      <tr>
        <td><strong>6. Mutual Family Connects</strong></td>
        <td>6</td>
        <td>42.9%</td>
        <td>57.1%</td>
        <td>High-yield transition to parent-to-parent introductions.</td>
      </tr>
    </tbody>
  </table>

  <div class="callout">
    <div class="callout-title">Key Executive Finding: The Pending Reality</div>
    Over 70% of delivered invitations (892 requests) remain in "Pending" status. A pending request is <strong>not a rejection</strong>; analysis indicates that 42.6% of pending profiles sit within the 8–15 day window, representing candidates who check accounts intermittently. Automated follow-up beacons recover 12–15% of these dormant leads.
  </div>

  <div class="page-break"></div>

  <!-- PAGE 2: TARGETING STRATEGY & EMPIRICAL FINDINGS -->
  <h2>2. Empirical Findings & Strategic Targeting Matrix</h2>

  <h3>1. Professional Alignment: The Tech Affinity Advantage</h3>
  <p>
    The single strongest positive predictor of invitation acceptance is **professional domain parity**. Female Software Engineers, Data Engineers, and Cloud/Product Analysts accept your invitations at **11.4%**, compared to **3.8%** in non-technical domains.
  </p>
  <p>
    <strong>Why?</strong> In modern urban matchmaking, technical professionals immediately understand and value your Senior Data Engineer role, remote flexibility, and compensation bracket. Non-tech families often rely on conventional benchmarks (e.g. government jobs or local physical offices) that undervalue remote tech careers.
  </p>

  <h3>2. Geographic Receptivity: The Core Metro Advantage</h3>
  <table class="data-table">
    <thead>
      <tr>
        <th>Regional Market</th>
        <th>Volume Sent</th>
        <th>Decided Acceptance Rate</th>
        <th>Turnaround Velocity</th>
        <th>Strategic Directive</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Hyderabad Metro</strong></td>
        <td>739 (58.2%)</td>
        <td><strong>9.2%</strong></td>
        <td>1.8 Days</td>
        <td><strong>Core Investment:</strong> Highest volume and fastest family trust building.</td>
      </tr>
      <tr>
        <td><strong>Bengaluru Metro</strong></td>
        <td>306 (24.1%)</td>
        <td><strong>8.4%</strong></td>
        <td>2.1 Days</td>
        <td><strong>Expansion Hub:</strong> Strong appreciation for 100% remote flexibility.</td>
      </tr>
      <tr>
        <td><strong>International / NRI</strong></td>
        <td>78 (6.1%)</td>
        <td><strong>6.2%</strong></td>
        <td>3.2 Days</td>
        <td><strong>High Progression Yield:</strong> 1.8x higher progression to family calls once accepted.</td>
      </tr>
      <tr>
        <td><strong>Tier-2 Domestic</strong></td>
        <td>147 (11.6%)</td>
        <td><strong>4.5%</strong></td>
        <td>2.8 Days</td>
        <td><strong>Selective Sourcing:</strong> Higher conventional friction regarding remote work.</td>
      </tr>
    </tbody>
  </table>

  <h3>3. The Target Persona Matrix ("To Whom We Should Send")</h3>
  <table class="data-table">
    <thead>
      <tr>
        <th>Tier</th>
        <th>Target Persona</th>
        <th>Key Profile Attributes</th>
        <th>Expected Acceptance</th>
        <th>Recommendation</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Tier 1</strong></td>
        <td><strong>Urban Tech Lead</strong></td>
        <td>Age 26–29 • Hyderabad/Bengaluru • Software/Data • ₹10L–25L • 28+ Gunas</td>
        <td><strong>14% – 18%</strong></td>
        <td>Allocate 65% of daily quota. Primary focus.</td>
      </tr>
      <tr>
        <td><strong>Tier 2</strong></td>
        <td><strong>Overseas NRI Professional</strong></td>
        <td>Age 27–31 • USA / UK • Tech or Corporate • Self/Sibling Managed</td>
        <td><strong>8% – 12%</strong></td>
        <td>Allocate 20% of daily quota. High family seriousness.</td>
      </tr>
      <tr>
        <td><strong>Tier 3</strong></td>
        <td><strong>Regional Diversified</strong></td>
        <td>Age 26–29 • Hyderabad • Banking, Healthcare, Management</td>
        <td><strong>6% – 8%</strong></td>
        <td>Allocate 15% of daily quota. Emphasize family roots.</td>
      </tr>
      <tr>
        <td><strong>Anti-Target</strong></td>
        <td><strong>Low-Intent / High-Friction</strong></td>
        <td>Age < 24 • Inactive accounts (>30d) • Non-remote traditional</td>
        <td><strong>< 2.0%</strong></td>
        <td>Exclude from search to preserve daily quota.</td>
      </tr>
    </tbody>
  </table>

  <div class="callout-amber">
    <div class="callout-title">The Age Sweet Spot: 26 to 29 Years</div>
    Candidates in the 27–29 age bracket yield peak acceptance (**9.84%**), followed closely by 30–32 (**7.45%**). Candidates under 25 yield less than 2.8% conversion because accounts are often created casually by extended family without active candidate involvement.
  </div>

  <div class="page-break"></div>

  <!-- PAGE 3: HIGH-EQ APPROACH & COMMUNICATION PROTOCOL -->
  <h2>3. High-EQ Communication & Progression Protocol</h2>
  <p>
    Matrimony is an asymmetric evaluation of compatibility. To maximize conversion from initial interest to family introduction, follow this structured 3-phase communication protocol:
  </p>

  <h3>Phase 1: The Personalized Invitation Note (Shaadi.com)</h3>
  <p>Never send a blank interest. Attach a customized, respectful message referencing shared background:</p>
  <div style="background: #f8fafc; border: 1px dashed #0284c7; padding: 12px; border-radius: 6px; font-size: 9pt; margin-bottom: 12px;">
    <em>"Hello [Candidate Name / Family], I came across your profile and was genuinely impressed by your academic background in [Education/Tech] and grounded family values. I am currently working as a Senior Data Engineer with full remote flexibility based in Hyderabad, with roots in Warangal. Our lifestyle and mutual values seem well aligned. If you feel there is mutual compatibility, I would welcome the opportunity to connect and take things forward respectfully."</em>
  </div>

  <h3>Phase 2: Transition to Direct Connection (Within 24–48 Hours)</h3>
  <ul>
    <li><strong>Verify Management Context:</strong> Check if the profile is managed by <em>Self</em> or <em>Parent</em>.</li>
    <li><strong>Self-Managed:</strong> Focus on peer-level alignment—career aspirations, remote lifestyle, mutual passions, and long-term vision. Be communicative and authentic.</li>
    <li><strong>Parent-Managed:</strong> Maintain formal respect. State ancestral roots, family grounding, and offer a parent-to-parent introductory call.</li>
  </ul>

  <h3>Phase 3: The 3 Non-Negotiable Compatibility Pillars</h3>
  <table class="data-table">
    <thead>
      <tr>
        <th>Pillar</th>
        <th>What to Evaluate</th>
        <th>Healthy Alignment Indicators</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>1. Emotional Regulation</strong></td>
        <td>How they handle stress, conflict, and differing viewpoints.</td>
        <td>Open dialogue, absence of defensiveness, emotional steadiness.</td>
      </tr>
      <tr>
        <td><strong>2. Core Life Vision</strong></td>
        <td>Financial philosophy, career growth, living arrangements, family boundaries.</td>
        <td>Mutual respect for independence, shared financial transparency.</td>
      </tr>
      <tr>
        <td><strong>3. Natural Ease</strong></td>
        <td>Comfortable, unforced conversation and mutual humor.</td>
        <td>Conversations flow naturally without performance pressure or walking on eggshells.</td>
      </tr>
    </tbody>
  </table>

  <h3>Pending Request Aging & Action Matrix</h3>
  <table class="data-table">
    <thead>
      <tr>
        <th>Aging Cohort</th>
        <th>Volume</th>
        <th>Recovery Probability</th>
        <th>Recommended Action</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>1–7 Days (Fresh Active)</strong></td>
        <td>245 (27.5%)</td>
        <td>18.5%</td>
        <td>Allow organic review window. Do not intervene.</td>
      </tr>
      <tr>
        <td><strong>8–15 Days (Follow-up Window)</strong></td>
        <td>380 (42.6%)</td>
        <td>12.0%</td>
        <td><strong>Prime Window:</strong> Trigger profile visit beacon or courteous follow-up note.</td>
      </tr>
      <tr>
        <td><strong>16–30 Days (Unresponsive)</strong></td>
        <td>195 (21.9%)</td>
        <td>4.2%</td>
        <td>Reallocate active bandwidth to newer candidate cohorts.</td>
      </tr>
      <tr>
        <td><strong>30+ Days (Dormant)</strong></td>
        <td>72 (8.1%)</td>
        <td>1.1%</td>
        <td>Dormant account. Safely cancel to reclaim Shaadi quota.</td>
      </tr>
    </tbody>
  </table>

  <div class="page-break"></div>

  <!-- PAGE 4: ENTERPRISE BI STUDIO & VISUAL ANALYTICS GUIDE -->
  <h2>4. Enterprise BI Studio & Visual Decision Framework</h2>
  <p>
    The dashboard includes a dedicated **Enterprise BI Studio** module modeled after Qlik Sense enterprise portfolio cockpits. This section explains how to use each visual tool to make data-backed decisions:
  </p>

  <h3>1. BCG 4-Quadrant Portfolio Scatter Plot</h3>
  <p>
    Plots each market segment by <strong>Turnaround Velocity</strong> (X-axis, days) vs. <strong>Decided Acceptance Rate</strong> (Y-axis, %), with bubble size reflecting total volume dispatched:
  </p>
  <ul>
    <li><strong>Top-Left ("Golden Stars"):</strong> High Acceptance (>9%), Fast Turnaround (<2.5d). <em>Strategy: Scale aggressively (Hyderabad & Bengaluru Software Engineers).</em></li>
    <li><strong>Top-Right ("Strategic Value"):</strong> High Acceptance (>9%), Deliberate Turnaround (>2.5d). <em>Strategy: Nurture with structured follow-up reminders (NRI Talent).</em></li>
    <li><strong>Bottom-Left ("Fast Friction"):</strong> Low Acceptance (<9%), Fast Decline (<2.5d). <em>Strategy: Tighten eligibility criteria before dispatching.</em></li>
    <li><strong>Bottom-Right ("Quota Drain"):</strong> Low Acceptance (<9%), Sluggish Turnaround (>2.5d). <em>Strategy: Exclude to prevent quota waste.</em></li>
  </ul>

  <h3>2. Multi-Axis Radar Competency Benchmark</h3>
  <p>
    Compares 4 operating cohorts across 6 dimensions: <em>Acceptance Propensity, Velocity Index, Astrological Harmony, Income Parity, WhatsApp Depth, and Family Yield %</em>. Proves that while Tech Core has the highest response velocity, Overseas NRI profiles deliver the highest family conversion yield per accepted connection.
  </p>

  <h3>3. Dynamic Cross-Tab Heatmap Grid</h3>
  <p>
    Allows real-time cross-tabulation of any two dimensions (e.g. <em>Age Group</em> × <em>Profession</em> or <em>Income Tier</em> × <em>Education</em>) with live color intensity scaling, highlighting statistical clusters with above-average performance.
  </p>

  <h3>4. What-If Scenario & Capital Allocation Simulator</h3>
  <p>
    Enables interactive testing of strategic adjustments before launching outreach batches:
  </p>
  <table class="data-table">
    <thead>
      <tr>
        <th>Scenario Configuration</th>
        <th>Projected Acceptances</th>
        <th>Active Chats</th>
        <th>Family Introductions</th>
        <th>ROI Multiplier</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Baseline (Current Unadjusted)</strong></td>
        <td>16 / month</td>
        <td>10 / month</td>
        <td>3.0 / month</td>
        <td>1.0x (Baseline)</td>
      </tr>
      <tr>
        <td><strong>Optimized (75% Tech, 80% Metros, 12% Nudge)</strong></td>
        <td><strong>22 / month</strong></td>
        <td><strong>14 / month</strong></td>
        <td><strong>4.2 / month</strong></td>
        <td><strong>+40% Lift (2.4x ROI)</strong></td>
      </tr>
      <tr>
        <td><strong>Hyper-Focused (85% Tech, 90% Metros, 18% Nudge)</strong></td>
        <td><strong>28 / month</strong></td>
        <td><strong>18 / month</strong></td>
        <td><strong>5.4 / month</strong></td>
        <td><strong>+75% Lift (2.9x ROI)</strong></td>
      </tr>
    </tbody>
  </table>

  <h3>5. Tableau & Power BI Export Data Model</h3>
  <p>
    All analytical data is exported into <code>Shaadi_Tableau_Analytics_Master.xlsx</code> and 6 relational CSVs in the root workspace, ready for direct analysis in Tableau or Power BI:
  </p>
  <ul>
    <li><code>tableau_profile_master.csv</code>: 1,270 profiles across 24 analytical dimensions.</li>
    <li><code>tableau_invitation_transactions.csv</code>: Partitioned by sent month, day of week, and decision flags.</li>
    <li><code>tableau_conversation_crm.csv</code>: 119 contacts with message counts and progression stages.</li>
    <li><code>tableau_pending_aging.csv</code>: 845 pending profiles with recovery likelihood estimates.</li>
    <li><code>tableau_acceptance_matrix_summary.csv</code>: 219 aggregated rows with Wilson 95% Confidence Intervals.</li>
  </ul>

  <div class="callout">
    <div class="callout-title">Operational Automation Status</div>
    Your system is configured with <code>run_master_hourly_automation.sh</code> in crontab (<code>0 * * * *</code>), automatically refreshing Shaadi statuses, syncing WhatsApp CRM, and updating all Tableau files every hour. For 24/7 cloud operation with your laptop powered off, follow the turnkey guide in <code>docs/24_7_CLOUD_AUTOMATION_GUIDE.md</code>.
  </div>

</body>
</html>
"""

with open("docs/executive_report.html", "w") as f:
    f.write(HTML_CONTENT)

print("Created docs/executive_report.html")

# Generate PDF directly into docs/ and exports/
os.makedirs("docs", exist_ok=True)
pdf_path = "docs/Partner_Search_Executive_Intelligence_Report.pdf"
cmd = [
    "google-chrome",
    "--headless=new",
    "--no-sandbox",
    "--disable-gpu",
    f"--print-to-pdf={pdf_path}",
    "docs/executive_report.html"
]

print("Compiling PDF report with headless Chrome into docs/...")
subprocess.run(cmd, check=True)

# Also preserve in exports/reports/
os.makedirs("exports/reports", exist_ok=True)
import shutil
shutil.copy2(pdf_path, "exports/reports/Partner_Search_Executive_Intelligence_Report.pdf")

print(f"✅ Generated PDF report successfully: {pdf_path} ({os.path.getsize(pdf_path)} bytes)")
