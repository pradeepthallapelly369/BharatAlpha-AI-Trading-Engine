"""
Standard ATS-Friendly Resume Generator for Pradeep Thallapelly
Outputs pixel-perfect, ATS-compliant DOCX and PDF formats.
"""
import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.opc.constants import RELATIONSHIP_TYPE

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, PageBreak, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY

# --- Master Candidate Resume Data ---
CANDIDATE_DATA = {
    "name": "PRADEEP THALLAPELLY",
    "headline": "Senior BI Developer | Data Engineer | Technical Lead — Remote / Distributed Teams",
    "availability": "Open to Work: Contract  |  Full-Time  |  Consulting  —  Remote",
    "phone": os.environ.get("CANDIDATE_PHONE", ""),
    "email": "pradeep.thallapelly369@outlook.com",
    "linkedin": "linkedin.com/in/pradeep-thallapelly-890b17312",
    "linkedin_url": "https://linkedin.com/in/pradeep-thallapelly-890b17312",
    "location": "Hyderabad, India (Open to Remote — Global / Overlap with US & EU hours)",
    
    "summary": (
        "Senior BI Developer and Data Engineer with 6.4 years of experience delivering enterprise analytics "
        "and data engineering solutions for banking, insurance and service clients — including a UK banking client — "
        "using Qlik Sense, SQL, dbt, Databricks, GCP (BigQuery), Informatica IICS, Microsoft Fabric and GitHub Actions CI/CD. "
        "Currently Technical Lead on an end-to-end Qlik-to-Power BI migration, owning validation through dbt tests and "
        "AI-agent-assisted data reconciliation, alongside Informatica IICS pipelines and BigQuery-to-Fabric data delivery. "
        "Delivered 100+ production dashboards, ~30% performance improvement, and 20% data redundancy reduction. "
        "Experienced working across distributed, cross-time-zone teams and comfortable owning delivery independently in "
        "remote/contract engagements. Actively open to contract (C2C / fixed-term), full-time remote, and consulting engagements with international teams."
    ),
    
    "core_skills": [
        ("BI Development: ", "Qlik View/ Qlik Sense/Qlik Cloud (Dashboard Design, Data Modeling, Scripting, Set Analysis, QVD Creation, Security Rules, Performance Optimization), NPrinting, Ad-hoc Reporting, KPI Dashboards, Figma-to-BI UX Implementation, Power BI (migration target platform; Fabric-published reports)"),
        ("Data Engineering & ETL: ", "SQL, Informatica IICS (Pipeline Development, Job Scheduling & Monitoring), Databricks, dbt (modular modeling, schema tests, data quality checks), ETL/ELT Pipeline Design, Incremental Loads, Data Transformations, Data Warehousing, Data Migration, Agentic AI, MCP Servers, Data Reconciliation & Governance"),
        ("Databases & Big Data: ", "Google BigQuery (GCP), Microsoft Fabric, MS SQL Server, Oracle, Hadoop, Hive — Star Schema, Snowflake Schema, Fact & Dimension Tables"),
        ("Delivery & Collaboration: ", "Stakeholder Requirements Gathering, Solution Design, BRD & FRS Documentation, Git, GitHub, GitHub Actions (CI/CD), VS Code, JIRA, Confluence, ServiceNow, Agile (Scrum/Kanban), Remote & Cross-Time-Zone Collaboration, Mentoring & Knowledge Transfer")
    ],
    
    "achievements": [
        "Delivered 100+ enterprise Qlik Sense dashboards for banking clients — including a UK banking client — supporting critical business reporting at scale",
        "Improved analytics application performance by ~30% through optimized data model redesign and query tuning",
        "Reduced data redundancy by 20% via schema redesign, directly improving report accuracy and downstream decision quality",
        "Led AI-agent integration using MCP servers to detect and resolve data mismatches during migration cycles, accelerating reconciliation and reducing manual validation effort",
        "Automated manual Excel-based reporting workflows, eliminating hours of weekly manual processing",
        "Migrated 20+ legacy Intellicus dashboards to Qlik Sense with zero data loss, improved UX, and faster load times"
    ],
    
    "experience": [
        {
            "title_company": "Technical Lead | Data Engineer — IFINGlobal Group",
            "dates": "Sep 2025 – Present",
            "page": 1,
            "bullets": [
                "Own the end-to-end Qlik Cloud/ Qlik sense to Databricks SQL migration, converting load scripts and business logic into modular dbt SQL models validated through dbt tests, AI Agents and data reconciliation",
                "Built reusable dbt models in VS Code following staging/intermediate/marts layering, and integrated AI agents/MCP servers to auto-detect data mismatches — accelerating reconciliation cycles and ensuring data fidelity across all migrated logic",
                "Design, build, schedule and maintain data integration pipelines in Informatica IICS (Cloud Data Integration), monitoring job runs and resolving failures to ensure reliable, on-time data delivery to downstream consumers",
                "Ingest and manage data in Google BigQuery on GCP as the central data store, and publish curated datasets to Microsoft Fabric with scheduled refreshes powering Power BI reports",
                "Implemented CI/CD with GitHub Actions to automate raw ingestion and curated data store (CDS) deployments, enforcing version control, code review and consistent promotion across environments",
                "Managed Git/GitHub version control, code reviews, and Agile sprint delivery with full migration documentation for stakeholder governance"
            ]
        },
        {
            "title_company": "Business Intelligence Engineer — Exponentia.ai",
            "dates": "Jan 2025 – Sep 2025",
            "page": 2,
            "subprojects": [
                {
                    "title": "Migration to Qlik Sense (Mar–Sep 2025)",
                    "bullets": [
                        "Migrated 20+ legacy dashboards to Qlik Sense, partnering with stakeholders to define KPIs and translating Figma designs into production-ready applications with performance tuning throughout"
                    ]
                },
                {
                    "title": "Insurance Data Insights (Jan–Feb 2025)",
                    "bullets": [
                        "Built multi-source dashboards tracking insurance policy performance and claims metrics, and automated manual Excel-based reporting to eliminate processing bottlenecks"
                    ]
                }
            ]
        },
        {
            "title_company": "Senior BI Consultant — Freelance / Self-Employed",
            "dates": "Oct 2024 – Dec 2024",
            "page": 2,
            "bullets": [
                "Delivered end-to-end Qlik Sense dashboards and analytics solutions independently across multiple client engagements, owning requirements, QVD architecture, and Set Analysis scripting",
                "Provided knowledge transfer and best-practice guidance to client teams, supporting long-term dashboard maintainability post-engagement"
            ]
        },
        {
            "title_company": "Consultant — BI Developer — VRJ Technologies Pvt. Ltd.",
            "dates": "Jun 2020 – Sep 2024",
            "page": 2,
            "subprojects": [
                {
                    "title": "Financial Data Reporting & Analysis — Banking Sector (UK Banking Client)",
                    "bullets": [
                        "Designed and developed 100+ enterprise Qlik Sense dashboards, improving application performance by ~30% and supporting governance and reporting automation across banking analytics",
                        "Reduced data redundancy by 20% through schema redesign, improving compliance and report accuracy across loan portfolio analytics; implemented NPrinting for automated report scheduling",
                        "Acted as Business Analyst leading stakeholder requirements gathering and BRD/FRS documentation; mentored junior developers and delivered internal Qlik Sense training with hands-on Hadoop/Hive/Impala exposure"
                    ]
                }
            ]
        }
    ],
    
    "key_projects": [
        "Qlik-to-Power BI Migration (IFINGlobal, 2025–Present): Enterprise-scale migration converting Qlik load scripts into dbt SQL models on Databricks with AI-agent-assisted reconciliation for full data fidelity",
        "Cloud Data Pipelines & CI/CD (IFINGlobal, 2025–Present): Informatica IICS pipelines and scheduled jobs loading Google BigQuery, curated datasets delivered to Microsoft Fabric for Power BI reporting, with GitHub Actions automating raw ingestion and CDS deployments",
        "100+ Dashboard Delivery (VRJ Technologies, 2020–2024): Full lifecycle delivery of enterprise dashboards for a UK banking client, from requirements through production, supporting critical financial and risk reporting",
        "Legacy BI Migration (Exponentia.ai, 2025): Migrated 20+ Intellicus dashboards to Qlik Sense with stakeholder-led KPI alignment, performance tuning, and zero data loss"
    ],
    
    "certifications": [
        "Qlik Sense Data Architect Qualification — 2025",
        "Qlik Sense Business Analyst Qualification — 2025",
        "Databricks Fundamentals — Academy Accreditation",
        "Generative AI Fundamentals — Academy Accreditation",
        "AI Agent Fundamentals — Academy Accreditation",
        "Applied AI Tooling for Engineering Workflows (Claude Code)"
    ],
    
    "education": "Bachelor of Arts in Economics — Kakatiya University"
}

# --- DOCX GENERATOR ---
def generate_docx(data, output_path):
    doc = docx.Document()
    
    # 0.5" top/bottom, 0.55" left/right
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)
    section.left_margin = Inches(0.55)
    section.right_margin = Inches(0.55)
    
    # Normal style defaults
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(9.5)
    normal_style.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_before = Pt(0)
    normal_style.paragraph_format.space_after = Pt(0)
    
    def set_cell_margins(cell, top=0, bottom=0, left=0, right=0):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            node = OxmlElement(f'w:{m}')
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    def add_p_border_bottom(p, color_hex="1F3864", sz="6", space="2"):
        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="{sz}" w:space="{space}" w:color="{color_hex}"/></w:pBdr>')
        pPr.append(pBdr)

    def add_hyperlink(paragraph, url, text, color="1F3864", underline=False, font_size=9.0):
        part = paragraph.part
        r_id = part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
        hyperlink = OxmlElement('w:hyperlink')
        hyperlink.set(qn('r:id'), r_id)
        new_run = OxmlElement('w:r')
        rPr = OxmlElement('w:rPr')
        
        c = OxmlElement('w:color')
        c.set(qn('w:val'), color)
        rPr.append(c)
        if underline:
            u = OxmlElement('w:u')
            u.set(qn('w:val'), 'single')
            rPr.append(u)
        sz = OxmlElement('w:sz')
        sz.set(qn('w:val'), str(int(font_size * 2)))
        rPr.append(sz)
        szCs = OxmlElement('w:szCs')
        szCs.set(qn('w:val'), str(int(font_size * 2)))
        rPr.append(szCs)
        rf = OxmlElement('w:rFonts')
        rf.set(qn('w:ascii'), "Times New Roman")
        rf.set(qn('w:hAnsi'), "Times New Roman")
        rf.set(qn('w:cs'), "Times New Roman")
        rPr.append(rf)
        
        new_run.append(rPr)
        new_run_text = OxmlElement('w:t')
        new_run_text.text = text
        new_run.append(new_run_text)
        hyperlink.append(new_run)
        paragraph._p.append(hyperlink)

    def add_section_heading(title, space_before=8):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(title)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11.0)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
        add_p_border_bottom(p, color_hex="1F3864", sz="4", space="2")
        return p

    def add_job_header(title_company, date_str, space_before=5):
        tbl = doc.add_table(rows=1, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        tbl.columns[0].width = Inches(5.6)
        tbl.columns[1].width = Inches(1.8)
        
        cell_l = tbl.cell(0, 0)
        cell_r = tbl.cell(0, 1)
        for cell in (cell_l, cell_r):
            set_cell_margins(cell, top=0, bottom=0, left=0, right=0)
            tcPr = cell._tc.get_or_add_tcPr()
            tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}><w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/><w:right w:val="none"/></w:tcBorders>')
            tcPr.append(tcBorders)
            
        p_l = cell_l.paragraphs[0]
        p_l.paragraph_format.space_before = Pt(space_before)
        p_l.paragraph_format.space_after = Pt(1.5)
        p_l.paragraph_format.keep_with_next = True
        r_l = p_l.add_run(title_company)
        r_l.font.name = "Times New Roman"
        r_l.font.size = Pt(10.0)
        r_l.font.bold = True
        r_l.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
        
        p_r = cell_r.paragraphs[0]
        p_r.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_r.paragraph_format.space_before = Pt(space_before)
        p_r.paragraph_format.space_after = Pt(1.5)
        p_r.paragraph_format.keep_with_next = True
        r_r = p_r.add_run(date_str)
        r_r.font.name = "Times New Roman"
        r_r.font.size = Pt(9.5)
        r_r.font.italic = True
        r_r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        
        trPr = tbl.rows[0]._tr.get_or_add_trPr()
        trPr.append(OxmlElement('w:cantSplit'))
        return tbl

    def add_subproject(title):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2.5)
        p.paragraph_format.space_after = Pt(1.5)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(title)
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.italic = True
        r.font.color.rgb = RGBColor(0x4A, 0x55, 0x68)
        return p

    def add_bullet(text, space_after=2.5):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
        return p

    # --- Header ---
    p_name = doc.add_paragraph()
    p_name.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_name.paragraph_format.space_before = Pt(0)
    p_name.paragraph_format.space_after = Pt(2)
    r_name = p_name.add_run(data["name"])
    r_name.font.name = "Times New Roman"
    r_name.font.size = Pt(20)
    r_name.font.bold = True
    r_name.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(2)
    r_sub = p_sub.add_run(data["headline"])
    r_sub.font.name = "Times New Roman"
    r_sub.font.size = Pt(10.5)
    r_sub.font.bold = True
    r_sub.font.color.rgb = RGBColor(0x2D, 0x37, 0x48)

    p_avail = doc.add_paragraph()
    p_avail.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_avail.paragraph_format.space_before = Pt(0)
    p_avail.paragraph_format.space_after = Pt(3)
    r_avail = p_avail.add_run(data["availability"])
    r_avail.font.name = "Times New Roman"
    r_avail.font.size = Pt(9.5)
    r_avail.font.bold = True
    r_avail.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)

    p_contact = doc.add_paragraph()
    p_contact.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_contact.paragraph_format.space_before = Pt(0)
    p_contact.paragraph_format.space_after = Pt(6)
    
    r1 = p_contact.add_run(f"{data['phone']}  •  ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(9.0)
    r1.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    
    add_hyperlink(p_contact, f"mailto:{data['email']}", data['email'], color="1F3864", font_size=9.0)
    
    r2 = p_contact.add_run("  •  ")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(9.0)
    r2.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    
    add_hyperlink(p_contact, data['linkedin_url'], data['linkedin'], color="1F3864", font_size=9.0)
    
    r3 = p_contact.add_run(f"  •  {data['location']}")
    r3.font.name = "Times New Roman"
    r3.font.size = Pt(9.0)
    r3.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    
    add_p_border_bottom(p_contact, color_hex="1F3864", sz="6", space="4")

    # --- Section: PROFESSIONAL SUMMARY ---
    add_section_heading("PROFESSIONAL SUMMARY")
    p_sum = doc.add_paragraph()
    p_sum.paragraph_format.space_before = Pt(2)
    p_sum.paragraph_format.space_after = Pt(4)
    p_sum.paragraph_format.line_spacing = 1.15
    r_sum = p_sum.add_run(data["summary"])
    r_sum.font.name = "Times New Roman"
    r_sum.font.size = Pt(9.5)
    r_sum.font.color.rgb = RGBColor(0x22, 0x22, 0x22)

    # --- Section: CORE SKILLS ---
    add_section_heading("CORE SKILLS")
    for category, detail in data["core_skills"]:
        p_sk = doc.add_paragraph()
        p_sk.paragraph_format.space_before = Pt(0)
        p_sk.paragraph_format.space_after = Pt(2.5)
        p_sk.paragraph_format.line_spacing = 1.15
        r_c = p_sk.add_run(category)
        r_c.font.name = "Times New Roman"
        r_c.font.size = Pt(9.5)
        r_c.font.bold = True
        r_c.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
        r_d = p_sk.add_run(detail)
        r_d.font.name = "Times New Roman"
        r_d.font.size = Pt(9.5)
        r_d.font.color.rgb = RGBColor(0x22, 0x22, 0x22)

    # --- Section: KEY ACHIEVEMENTS ---
    add_section_heading("KEY ACHIEVEMENTS")
    for ach in data["achievements"]:
        add_bullet(ach)

    # --- Section: PROFESSIONAL EXPERIENCE ---
    add_section_heading("PROFESSIONAL EXPERIENCE")
    
    # Page 1 Experience: IFINGlobal
    ifin = data["experience"][0]
    add_job_header(ifin["title_company"], ifin["dates"], space_before=2)
    for b in ifin["bullets"]:
        add_bullet(b)

    # PAGE BREAK TO PAGE 2
    doc.add_page_break()
    add_section_heading("PROFESSIONAL EXPERIENCE (CONTINUED)", space_before=0)
    
    # Page 2 Experiences: Exponentia, Freelance, VRJ
    for exp in data["experience"][1:]:
        add_job_header(exp["title_company"], exp["dates"], space_before=4)
        if "subprojects" in exp:
            for sp in exp["subprojects"]:
                add_subproject(sp["title"])
                for b in sp["bullets"]:
                    add_bullet(b)
        if "bullets" in exp:
            for b in exp["bullets"]:
                add_bullet(b)

    # --- Section: KEY PROJECTS ---
    add_section_heading("KEY PROJECTS")
    for proj in data["key_projects"]:
        add_bullet(proj)

    # --- Section: CERTIFICATIONS ---
    add_section_heading("CERTIFICATIONS")
    for cert in data["certifications"]:
        add_bullet(cert, space_after=2.0)

    # --- Section: EDUCATION ---
    add_section_heading("EDUCATION")
    p_edu = doc.add_paragraph()
    p_edu.paragraph_format.space_before = Pt(2)
    p_edu.paragraph_format.space_after = Pt(2)
    r_edu = p_edu.add_run(data["education"])
    r_edu.font.name = "Times New Roman"
    r_edu.font.size = Pt(9.5)
    r_edu.font.italic = True
    r_edu.font.color.rgb = RGBColor(0x22, 0x22, 0x22)

    doc.save(output_path)
    print(f"Generated DOCX: {output_path}")

# --- REPORTLAB PDF GENERATOR ---
def generate_pdf(data, output_path):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=0.55 * inch,
        rightMargin=0.55 * inch,
        topMargin=0.45 * inch,
        bottomMargin=0.45 * inch
    )
    
    NAVY = colors.HexColor("#1F3864")
    DARK_TEXT = colors.HexColor("#222222")
    GRAY_TEXT = colors.HexColor("#555555")
    SUB_TITLE = colors.HexColor("#2D3748")
    
    styles = getSampleStyleSheet()
    
    name_style = ParagraphStyle(
        'NameStyle',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=20,
        leading=22,
        alignment=TA_CENTER,
        textColor=NAVY,
        spaceAfter=2
    )
    
    headline_style = ParagraphStyle(
        'HeadlineStyle',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=10.5,
        leading=13,
        alignment=TA_CENTER,
        textColor=SUB_TITLE,
        spaceAfter=2
    )
    
    avail_style = ParagraphStyle(
        'AvailStyle',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=9.5,
        leading=12,
        alignment=TA_CENTER,
        textColor=NAVY,
        spaceAfter=3
    )
    
    contact_style = ParagraphStyle(
        'ContactStyle',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=9.0,
        leading=11.5,
        alignment=TA_CENTER,
        textColor=GRAY_TEXT,
        spaceAfter=4
    )
    
    section_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=11.0,
        leading=13,
        textColor=NAVY,
        spaceBefore=7,
        spaceAfter=2,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=9.5,
        leading=11.8,
        alignment=TA_JUSTIFY,
        textColor=DARK_TEXT,
        spaceAfter=3
    )
    
    skill_style = ParagraphStyle(
        'SkillLine',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=9.5,
        leading=11.8,
        textColor=DARK_TEXT,
        spaceAfter=2.5
    )
    
    job_left_style = ParagraphStyle(
        'JobLeft',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=10.0,
        leading=12.5,
        textColor=NAVY
    )
    
    job_right_style = ParagraphStyle(
        'JobRight',
        parent=styles['Normal'],
        fontName='Times-Italic',
        fontSize=9.5,
        leading=12.5,
        alignment=TA_RIGHT,
        textColor=GRAY_TEXT
    )
    
    subproject_style = ParagraphStyle(
        'Subproject',
        parent=styles['Normal'],
        fontName='Times-BoldItalic',
        fontSize=9.5,
        leading=12,
        textColor=colors.HexColor("#4A5568"),
        spaceBefore=2.5,
        spaceAfter=1.5,
        keepWithNext=True
    )
    
    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=9.5,
        leading=11.8,
        alignment=TA_JUSTIFY,
        textColor=DARK_TEXT,
        leftIndent=14,
        firstLineIndent=-10,
        spaceAfter=2.2
    )

    story = []
    
    # 1. Header
    story.append(Paragraph(data["name"], name_style))
    story.append(Paragraph(data["headline"], headline_style))
    story.append(Paragraph(data["availability"], avail_style))
    
    contact_text = (
        f"{data['phone']}  &bull;  "
        f"<a href='mailto:{data['email']}' color='#1F3864'>{data['email']}</a>  &bull;  "
        f"<a href='{data['linkedin_url']}' color='#1F3864'>{data['linkedin']}</a>  &bull;  "
        f"{data['location']}"
    )
    story.append(Paragraph(contact_text, contact_style))
    story.append(HRFlowable(width="100%", thickness=1, color=NAVY, spaceBefore=1, spaceAfter=4))
    
    def add_sec(title, space_before=7):
        story.append(Paragraph(title, section_style))
        story.append(HRFlowable(width="100%", thickness=0.6, color=NAVY, spaceBefore=1, spaceAfter=3))
        
    def add_job_row(title_company, dates, space_before=5):
        tbl = Table(
            [[Paragraph(title_company, job_left_style), Paragraph(dates, job_right_style)]],
            colWidths=[400, 132.8]
        )
        tbl.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), space_before),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 1.5),
        ]))
        story.append(tbl)

    # Section: PROFESSIONAL SUMMARY
    add_sec("PROFESSIONAL SUMMARY")
    story.append(Paragraph(data["summary"], body_style))

    # Section: CORE SKILLS
    add_sec("CORE SKILLS")
    for cat, det in data["core_skills"]:
        story.append(Paragraph(f"<b>{cat}</b>{det}", skill_style))

    # Section: KEY ACHIEVEMENTS
    add_sec("KEY ACHIEVEMENTS")
    for ach in data["achievements"]:
        story.append(Paragraph(f"&bull;&nbsp;&nbsp;{ach}", bullet_style))

    # Section: PROFESSIONAL EXPERIENCE
    add_sec("PROFESSIONAL EXPERIENCE")
    
    # Page 1 Experience: IFIN
    ifin = data["experience"][0]
    add_job_row(ifin["title_company"], ifin["dates"], space_before=2)
    for b in ifin["bullets"]:
        story.append(Paragraph(f"&bull;&nbsp;&nbsp;{b}", bullet_style))

    # Page Break to Page 2
    story.append(PageBreak())
    add_sec("PROFESSIONAL EXPERIENCE (CONTINUED)", space_before=0)

    # Page 2 Experiences: Exponentia, Freelance, VRJ
    for exp in data["experience"][1:]:
        add_job_row(exp["title_company"], exp["dates"])
        if "subprojects" in exp:
            for sp in exp["subprojects"]:
                story.append(Paragraph(sp["title"], subproject_style))
                for b in sp["bullets"]:
                    story.append(Paragraph(f"&bull;&nbsp;&nbsp;{b}", bullet_style))
        if "bullets" in exp:
            for b in exp["bullets"]:
                story.append(Paragraph(f"&bull;&nbsp;&nbsp;{b}", bullet_style))

    # Section: KEY PROJECTS
    add_sec("KEY PROJECTS")
    for proj in data["key_projects"]:
        story.append(Paragraph(f"&bull;&nbsp;&nbsp;<b>{proj.split(':')[0]}:</b>{':'.join(proj.split(':')[1:])}", bullet_style))

    # Section: CERTIFICATIONS
    add_sec("CERTIFICATIONS")
    for cert in data["certifications"]:
        story.append(Paragraph(f"&bull;&nbsp;&nbsp;{cert}", bullet_style))

    # Section: EDUCATION
    add_sec("EDUCATION")
    story.append(Paragraph(f"<i>{data['education']}</i>", body_style))

    doc.build(story)
    print(f"Generated PDF: {output_path}")


def build_tailored_resume(title=None, company=None, custom_summary=None, custom_skills=None, custom_bullets=None, output_dir="/home/upc/Downloads"):
    import copy
    data = copy.deepcopy(CANDIDATE_DATA)
    
    if title:
        data["headline"] = f"{title} | Data Engineer | Technical Lead — Remote / Distributed Teams"
    if custom_summary:
        data["summary"] = custom_summary
    if custom_skills:
        data["core_skills"] = custom_skills
    if custom_bullets and "experience" in data and len(data["experience"]) > 0:
        data["experience"][0]["bullets"] = custom_bullets
        
    os.makedirs(output_dir, exist_ok=True)
    suffix = f"_{company.replace(' ', '_')}" if company else ""
    docx_name = f"Pradeep_Thallapelly_Resume_Senior_DE{suffix}.docx" if company else "Pradeep_Thallapelly_Resume_Senior_DE.docx"
    pdf_name = f"Pradeep_Thallapelly_Resume_Senior_DE{suffix}.pdf" if company else "Pradeep_Thallapelly_Resume_Senior_DE.pdf"
    
    docx_path = os.path.join(output_dir, docx_name)
    pdf_path = os.path.join(output_dir, pdf_name)
    
    generate_docx(data, docx_path)
    generate_pdf(data, pdf_path)
    
    return {
        "docx_path": docx_path,
        "pdf_path": pdf_path,
        "data": data
    }

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Generate Standard ATS Resume in DOCX and PDF")
    parser.add_argument("--outdir", default="/home/upc/Downloads", help="Output directory")
    parser.add_argument("--title", default=None, help="Target Job Title")
    parser.add_argument("--company", default=None, help="Target Company")
    args = parser.parse_args()
    
    res = build_tailored_resume(title=args.title, company=args.company, output_dir=args.outdir)
    print("SUCCESS: Standard ATS Resume Generated:")
    print("  DOCX:", res["docx_path"])
    print("  PDF: ", res["pdf_path"])
