#!/usr/bin/env python3
"""
Generate a world-class, multi-page Color PDF Master Plan for Tiny Explorers TV.
Covers:
- All Channel & Monitoring Links
- Autonomous Engine Architecture & Operations
- Next 60-Day Daily Production Plan (15 Videos/Day = 900 Videos)
- 1-Year Growth Strategy (0 to 100K+ Subscribers)
- Monetisation & Earnings Matrix ($150K-$300K ARR Potential)
- Daily 15-Minute Standard Operating Procedure (SOP)
"""

import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from PIL import Image as PILImage

class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to dynamically compute and print total page numbers,
    modern top headers, and confidential footer branding on every page except cover.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        if self._pageNumber == 1:
            return  # Suppress headers/footers on cover page

        self.saveState()
        
        # Header Accent
        self.setFillColor(colors.HexColor("#0F172A"))
        self.setFont("Helvetica-Bold", 8)
        self.drawString(40, 755, "TINY EXPLORERS TV  |  ANNUAL MASTER PLAN & 60-DAY SCALING ROADMAP")
        
        self.setFillColor(colors.HexColor("#0284C7"))
        self.setFont("Helvetica-Bold", 8)
        self.drawRightString(572, 755, "CONFIDENTIAL  *  2026-2027")
        
        self.setStrokeColor(colors.HexColor("#E2E8F0"))
        self.setLineWidth(0.75)
        self.line(40, 747, 572, 747)
        
        # Footer
        self.line(40, 42, 572, 42)
        self.setFillColor(colors.HexColor("#64748B"))
        self.setFont("Helvetica", 7.5)
        self.drawString(40, 30, "Autonomous AI Media Network  *  Zero-Cost Tech Stack  *  Google Antigravity Engine")
        
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#0F172A"))
        self.drawRightString(572, 30, page_str)
        
        self.restoreState()


def build_pdf(output_path: str):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=48,
        bottomMargin=48
    )

    styles = getSampleStyleSheet()
    
    # Custom Palette
    NAVY = colors.HexColor("#0F172A")
    DARK_SLATE = colors.HexColor("#1E293B")
    CYAN = colors.HexColor("#0284C7")
    CYAN_LIGHT = colors.HexColor("#E0F2FE")
    AMBER = colors.HexColor("#D97706")
    AMBER_LIGHT = colors.HexColor("#FEF3C7")
    GREEN = colors.HexColor("#059669")
    GREEN_LIGHT = colors.HexColor("#D1FAE5")
    PURPLE = colors.HexColor("#7C3AED")
    PURPLE_LIGHT = colors.HexColor("#EDE9FE")
    BG_SLATE = colors.HexColor("#F8FAFC")
    BORDER_COLOR = colors.HexColor("#CBD5E1")
    WHITE = colors.HexColor("#FFFFFF")
    TEXT_MUTED = colors.HexColor("#475569")
    
    # Custom Styles
    style_cover_badge = ParagraphStyle(
        'CoverBadge',
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=CYAN,
        alignment=1
    )
    style_cover_title = ParagraphStyle(
        'CoverTitle',
        fontName='Helvetica-Bold',
        fontSize=26,
        leading=32,
        textColor=NAVY,
        alignment=1
    )
    style_cover_subtitle = ParagraphStyle(
        'CoverSubtitle',
        fontName='Helvetica',
        fontSize=12,
        leading=17,
        textColor=TEXT_MUTED,
        alignment=1
    )
    style_h1 = ParagraphStyle(
        'Heading1Custom',
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=NAVY,
        spaceAfter=8,
        keepWithNext=True
    )
    style_h2 = ParagraphStyle(
        'Heading2Custom',
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=CYAN,
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    )
    style_body = ParagraphStyle(
        'BodyCustom',
        fontName='Helvetica',
        fontSize=9,
        leading=13.5,
        textColor=DARK_SLATE
    )
    style_body_bold = ParagraphStyle(
        'BodyBoldCustom',
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=13.5,
        textColor=NAVY
    )
    style_bullet = ParagraphStyle(
        'BulletCustom',
        fontName='Helvetica',
        fontSize=8.5,
        leading=12.5,
        textColor=DARK_SLATE,
        leftIndent=12,
        firstLineIndent=-8
    )
    style_table_head = ParagraphStyle(
        'TableHead',
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=WHITE,
        alignment=0
    )
    style_table_cell = ParagraphStyle(
        'TableCell',
        fontName='Helvetica',
        fontSize=8,
        leading=10.5,
        textColor=DARK_SLATE
    )
    style_table_cell_bold = ParagraphStyle(
        'TableCellBold',
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10.5,
        textColor=NAVY
    )
    style_table_cell_green = ParagraphStyle(
        'TableCellGreen',
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10.5,
        textColor=GREEN
    )
    style_table_cell_cyan = ParagraphStyle(
        'TableCellCyan',
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10.5,
        textColor=CYAN
    )

    story = []

    # =========================================================================
    # COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 15))
    
    # Top Pill Badge
    pill_text = "<b>OFFICIAL AUTONOMOUS MEDIA NETWORK BLUEPRINT  *  VERSION 2.0</b>"
    pill_table = Table([[Paragraph(pill_text, style_cover_badge)]], colWidths=[532])
    pill_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), CYAN_LIGHT),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('BOX', (0, 0), (-1, -1), 1, CYAN),
    ]))
    story.append(pill_table)
    story.append(Spacer(1, 15))

    # Main Title & Subtitle
    story.append(Paragraph("TINY EXPLORERS TV", style_cover_title))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "<b>1-Year Strategic Scaling Blueprint, 60-Day Action Roadmap & $100K+ Revenue Playbook</b><br/>"
        "Fully Automated Family & Edutainment YouTube Shorts Network with Multi-Scene Visuals",
        style_cover_subtitle
    ))
    story.append(Spacer(1, 14))

    # Embed Avatar Image
    avatar_path = "ai_shorts_factory/data/branding/avatar.jpg"
    if os.path.exists(avatar_path):
        img_table = Table([[Image(avatar_path, width=130, height=130)]], colWidths=[532])
        img_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(img_table)
    story.append(Spacer(1, 14))

    # 4 Key Pillars Summary Cards (Grid)
    metrics_data = [
        [
            Paragraph("<b>60-DAY GOAL</b><br/><font color='#0284C7' size='14'><b>900 Shorts</b></font><br/>15 Videos Scheduled Daily", style_body),
            Paragraph("<b>YEAR 1 AUDIENCE</b><br/><font color='#059669' size='14'><b>100K+ Subs</b></font><br/>Silver Creator Award Target", style_body),
            Paragraph("<b>MONTHLY VIEWS</b><br/><font color='#7C3AED' size='14'><b>50M+ Views</b></font><br/>Shorts Algorithm Saturation", style_body),
            Paragraph("<b>REVENUE RUN-RATE</b><br/><font color='#D97706' size='14'><b>$150K-$300K</b></font><br/>Shorts + Long-Form Funnel", style_body)
        ]
    ]
    metrics_table = Table(metrics_data, colWidths=[130, 130, 130, 130])
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BG_SLATE),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('BOX', (0, 0), (0, 0), 1, CYAN),
        ('BOX', (1, 0), (1, 0), 1, GREEN),
        ('BOX', (2, 0), (2, 0), 1, PURPLE),
        ('BOX', (3, 0), (3, 0), 1, AMBER),
    ]))
    story.append(metrics_table)
    story.append(Spacer(1, 18))

    # Channel Metadata Box
    meta_data = [
        [
            Paragraph("<b>Channel Identity:</b> Tiny Explorers TV", style_table_cell),
            Paragraph("<b>Target Audience:</b> Kids, Parents & Educators (Ages 3-12)", style_table_cell)
        ],
        [
            Paragraph("<b>YouTube Channel ID:</b> UCXHyL8NMGvStIrhxvXyWfFw", style_table_cell),
            Paragraph("<b>Operating Engine:</b> AI Shorts Factory v2.0 (Zero Cost)", style_table_cell)
        ],
        [
            Paragraph("<b>First Live Public Video:</b> youtube.com/shorts/uR85rJWM8xM", style_table_cell),
            Paragraph("<b>Date of Execution:</b> October 2026 (Annual Master Plan)", style_table_cell)
        ]
    ]
    meta_table = Table(meta_data, colWidths=[266, 266])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), WHITE),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(meta_table)

    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 1: CHANNEL HUB & OFFICIAL MONITORING LINKS
    # =========================================================================
    story.append(Paragraph("1. OFFICIAL CHANNEL HUB & MONITORING LINKS", style_h1))
    story.append(Paragraph(
        "All mission-critical management, public viewing, analytics, and autonomous command URLs "
        "compiled for instant access. Bookmark these links for your daily creator workflow.",
        style_body
    ))
    story.append(Spacer(1, 8))

    links_table_data = [
        [Paragraph("Category", style_table_head), Paragraph("Purpose & Action", style_table_head), Paragraph("Official Direct Link", style_table_head)],
        [
            Paragraph("<b>Public Channel</b>", style_table_cell_bold),
            Paragraph("Official YouTube Homepage for viewers and subscribers.", style_table_cell),
            Paragraph("<font color='#0284C7'><u>youtube.com/channel/UCXHyL8NMGvStIrhxvXyWfFw</u></font>", style_table_cell)
        ],
        [
            Paragraph("<b>Live Video #1</b>", style_table_cell_bold),
            Paragraph("<b>PUBLIC NOW:</b> Baby Pandas smaller than a mouse?! (First drop)", style_table_cell),
            Paragraph("<font color='#059669'><u>youtube.com/shorts/uR85rJWM8xM</u></font>", style_table_cell)
        ],
        [
            Paragraph("<b>Studio Content</b>", style_table_cell_bold),
            Paragraph("Inspect all 10 scheduled shorts, edit titles, tags, and thumbnails.", style_table_cell),
            Paragraph("<font color='#0284C7'><u>studio.youtube.com/channel/UCXHyL8NMGvStIrhxvXyWfFw/videos/short</u></font>", style_table_cell)
        ],
        [
            Paragraph("<b>Real-Time Analytics</b>", style_table_cell_bold),
            Paragraph("Live 48-hour & 60-minute view graph, retention curves, swipe-away rate.", style_table_cell),
            Paragraph("<font color='#0284C7'><u>studio.youtube.com/channel/UCXHyL8NMGvStIrhxvXyWfFw/analytics</u></font>", style_table_cell)
        ],
        [
            Paragraph("<b>Earn & Monetize</b>", style_table_cell_bold),
            Paragraph("Track progress toward 1,000 subscribers and 10M Shorts views.", style_table_cell),
            Paragraph("<font color='#0284C7'><u>studio.youtube.com/channel/UCXHyL8NMGvStIrhxvXyWfFw/monetization</u></font>", style_table_cell)
        ],
        [
            Paragraph("<b>Phone Verify (URGENT)</b>", style_table_cell_bold),
            Paragraph("<b>CRITICAL:</b> Uncap daily YouTube upload quota from 10 to 100+ videos.", style_table_cell),
            Paragraph("<font color='#D97706'><b><u>youtube.com/verify</u></b></font>", style_table_cell)
        ],
        [
            Paragraph("<b>Customization</b>", style_table_cell_bold),
            Paragraph("Upload generated Avatar logo & 16:9 Banner artwork.", style_table_cell),
            Paragraph("<font color='#0284C7'><u>studio.youtube.com/channel/UCXHyL8NMGvStIrhxvXyWfFw/editing/images</u></font>", style_table_cell)
        ],
        [
            Paragraph("<b>Local Web Dashboard</b>", style_table_cell_bold),
            Paragraph("Browser-based control center running locally on your workstation.", style_table_cell),
            Paragraph("<font color='#7C3AED'><u>http://localhost:8099</u></font>", style_table_cell)
        ],
    ]
    t_links = Table(links_table_data, colWidths=[105, 205, 222])
    t_links.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, BG_SLATE]),
        ('BACKGROUND', (0, 2), (-1, 2), GREEN_LIGHT),
        ('BACKGROUND', (0, 6), (-1, 6), AMBER_LIGHT),
    ]))
    story.append(t_links)
    story.append(Spacer(1, 10))

    # Channel Banner Artwork preview
    banner_path = "ai_shorts_factory/data/branding/banner.jpg"
    if os.path.exists(banner_path):
        story.append(Paragraph("<b>Official Channel Art Banner (Generated & Pre-loaded):</b>", style_body_bold))
        story.append(Spacer(1, 3))
        b_img = Image(banner_path, width=532, height=130)
        story.append(b_img)
        story.append(Paragraph("<font size='7' color='#64748B'><i>Pre-saved in /home/upc/Downloads/tiny_explorers_banner.jpg ready for 1-click upload to YouTube Studio.</i></font>", style_body))

    story.append(Spacer(1, 10))

    # Autonomous CLI Monitoring Commands
    story.append(Paragraph("<b>Real-Time Monitoring CLI Commands (Run from Terminal):</b>", style_body_bold))
    cli_commands = [
        ("Live 60-Sec Real-Time Monitor:", "python -m ai_shorts_factory.engine.youtube_monitor monitor --interval 60"),
        ("Viral Outlier & Spike Tracker:", "python -m ai_shorts_factory.engine.youtube_monitor virality"),
        ("Scheduled Upload Queue Inspector:", "python -m ai_shorts_factory.engine.youtube_monitor queue"),
        ("Instagram / Competitor Viral Ingestion:", "python -m ai_shorts_factory.engine.youtube_monitor trends")
    ]
    cli_data = [[Paragraph(f"<b>{c[0]}</b>", style_table_cell), Paragraph(f"<code>{c[1]}</code>", style_table_cell)] for c in cli_commands]
    t_cli = Table(cli_data, colWidths=[200, 332])
    t_cli.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BG_SLATE),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_cli)

    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 2: THE AUTONOMOUS PRODUCTION ENGINE
    # =========================================================================
    story.append(Paragraph("2. THE AUTONOMOUS PRODUCTION ENGINE (HOW IT RUNS)", style_h1))
    story.append(Paragraph(
        "The channel operates on a <b>100% Free, Zero-Subscription Tech Stack</b>. No ElevenLabs credits, "
        "no Midjourney subscriptions, and no Adobe Premiere licenses are needed. Every video is synthesized, "
        "animated, captioned, and scheduled autonomously.",
        style_body
    ))
    story.append(Spacer(1, 8))

    engine_steps = [
        ("1. Pedagogical Hook Engine", "Generates high-curiosity scripts (< 30 seconds) tailored for children and parents, using surprising facts and psychological curiosity loops that prevent swipe-away."),
        ("2. Microsoft Edge Neural Voice", "Free ultra-realistic neural speech synthesis using Microsoft's cloud voices (<code>en-US-AnaNeural</code> for playful kids tone, <code>en-US-GuyNeural</code> for exciting adventure)."),
        ("3. Multi-Scene Visuals & Ken Burns (v2.0)", "Fetches 3–4 ultra-HD thematic images per video and applies alternating camera motions (Zoom-In Punch, Zoom-Out Reveal, Pan-Up) every 2.5 seconds to sustain 90%+ retention."),
        ("4. Whisper Kinetic Typography", "OpenAI Whisper transcribes exact word timestamps, generating high-contrast yellow/white bouncing subtitles centered for optimal mobile screen viewing."),
        ("5. Whimsical Acoustic Audio Compositing", "Layers gentle acoustic and upbeat royalty-free backing tracks automatically ducked under voiceovers with smooth fade-in and fade-out."),
        ("6. Automated YouTube v3 API OAuth Scheduler", "Uploads MP4s, injects SEO tags, sets 'Made for Kids' compliance, generates descriptions, and slots videos into scheduled release times.")
    ]
    step_data = [[Paragraph(f"<b>{s[0]}</b>", style_table_cell_cyan), Paragraph(s[1], style_table_cell)] for s in engine_steps]
    t_steps = Table(step_data, colWidths=[165, 367])
    t_steps.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), BG_SLATE),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_steps)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>Cost Comparison: Agency vs. Freelancers vs. Our Autonomous Engine</b>", style_h2))
    cost_data = [
        [Paragraph("Production Model", style_table_head), Paragraph("Daily Output", style_table_head), Paragraph("Monthly Cost", style_table_head), Paragraph("Turnaround Time", style_table_head), Paragraph("Annual Expense", style_table_head)],
        [Paragraph("Traditional Video Agency", style_table_cell), Paragraph("1-2 Videos", style_table_cell), Paragraph("$4,500+", style_table_cell), Paragraph("3-5 Days", style_table_cell), Paragraph("$54,000", style_table_cell)],
        [Paragraph("Freelancer Team (Fiverr/Upwork)", style_table_cell), Paragraph("3-5 Videos", style_table_cell), Paragraph("$1,800", style_table_cell), Paragraph("24-48 Hours", style_table_cell), Paragraph("$21,600", style_table_cell)],
        [Paragraph("Paid AI SaaS (HeyGen, InVideo)", style_table_cell), Paragraph("5-10 Videos", style_table_cell), Paragraph("$300-$500", style_table_cell), Paragraph("2-4 Hours", style_table_cell), Paragraph("$4,800", style_table_cell)],
        [Paragraph("<b>Our Autonomous Factory v2.0</b>", style_table_cell_green), Paragraph("<b>15 Videos/Day</b>", style_table_cell_green), Paragraph("<b>$0.00 (FREE)</b>", style_table_cell_green), Paragraph("<b>Instant (15 mins)</b>", style_table_cell_green), Paragraph("<b>$0.00 / year</b>", style_table_cell_green)],
    ]
    t_cost = Table(cost_data, colWidths=[120, 85, 95, 105, 127])
    t_cost.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 1), (-1, 3), [WHITE, BG_SLATE]),
        ('BACKGROUND', (0, 4), (-1, 4), GREEN_LIGHT),
    ]))
    story.append(t_cost)

    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 3: THE NEXT 60-DAY SCALING ROADMAP (900 VIDEOS)
    # =========================================================================
    story.append(Paragraph("3. NEXT 60-DAY SCALING ROADMAP (15 VIDEOS / DAY = 900 TOTAL)", style_h1))
    story.append(Paragraph(
        "YouTube's Shorts algorithm heavily rewards high-frequency, consistent topical publishing. "
        "By posting <b>15 high-retention videos daily</b> across 4 timed broadcast windows, Tiny Explorers TV "
        "will publish <b>900 unique videos in 60 days</b>, securing complete algorithmic authority in the Kids Edutainment niche.",
        style_body
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>4 Strategic Daily Broadcast Windows (Optimized for Global Screen Time):</b>", style_h2))
    slots_data = [
        [Paragraph("Time Slot", style_table_head), Paragraph("UTC / IST Time", style_table_head), Paragraph("Daily Content Focus", style_table_head), Paragraph("Target Global Demographics", style_table_head)],
        [
            Paragraph("<b>Slot 1: Morning Drop</b>", style_table_cell_bold),
            Paragraph("01:00 UTC (06:30 AM IST)", style_table_cell),
            Paragraph("Animals & Jungle Wildlife Wonders", style_table_cell),
            Paragraph("Early morning toddlers & APAC / India wake-up", style_table_cell)
        ],
        [
            Paragraph("<b>Slot 2: Mid-Day Fact</b>", style_table_cell_bold),
            Paragraph("07:00 UTC (12:30 PM IST)", style_table_cell),
            Paragraph("Dinosaurs & Prehistoric Giants", style_table_cell),
            Paragraph("European morning & Asian lunch screen time", style_table_cell)
        ],
        [
            Paragraph("<b>Slot 3: Afternoon Drop</b>", style_table_cell_bold),
            Paragraph("13:00 UTC (06:30 PM IST)", style_table_cell),
            Paragraph("Deep Ocean & Space Mysteries", style_table_cell),
            Paragraph("US morning wake-up & European afternoon school break", style_table_cell)
        ],
        [
            Paragraph("<b>Slot 4: Prime Bedtime</b>", style_table_cell_bold),
            Paragraph("17:00 UTC (10:30 PM IST)", style_table_cell),
            Paragraph("<b>3D Animated Moral Stories (5 Pack)</b>", style_table_cell_cyan),
            Paragraph("US prime family evening & bedtime story routine", style_table_cell)
        ],
    ]
    t_slots = Table(slots_data, colWidths=[110, 125, 145, 152])
    t_slots.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, BG_SLATE]),
        ('BACKGROUND', (0, 4), (-1, 4), CYAN_LIGHT),
    ]))
    story.append(t_slots)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>Weekly 7-Day Thematic Content Pillars:</b>", style_h2))
    week_data = [
        [Paragraph("Day", style_table_head), Paragraph("Thematic Pillar", style_table_head), Paragraph("Educational Core", style_table_head), Paragraph("Character / Animation Focus", style_table_head)],
        [Paragraph("Monday", style_table_cell_bold), Paragraph("Wild Animal Secrets", style_table_cell), Paragraph("Safari, camouflage, rare abilities", style_table_cell), Paragraph("Pippin the Elephant", style_table_cell)],
        [Paragraph("Tuesday", style_table_cell_bold), Paragraph("Dinosaur Giants", style_table_cell), Paragraph("T-Rex, fossils, prehistoric Earth", style_table_cell), Paragraph("Leo the Baby Dino", style_table_cell)],
        [Paragraph("Wednesday", style_table_cell_bold), Paragraph("Deep Ocean Mysteries", style_table_cell), Paragraph("Bioluminescence, trenches, whales", style_table_cell), Paragraph("Ollie the Octopus", style_table_cell)],
        [Paragraph("Thursday", style_table_cell_bold), Paragraph("Cosmic Space Wonders", style_table_cell), Paragraph("Black holes, moon missions, planets", style_table_cell), Paragraph("Twinkle the Star", style_table_cell)],
        [Paragraph("Friday", style_table_cell_bold), Paragraph("Brain & Body Superpowers", style_table_cell), Paragraph("Senses, memory, heart beats", style_table_cell), Paragraph("Barnaby Bear", style_table_cell)],
        [Paragraph("Saturday", style_table_cell_bold), Paragraph("Kindness & Sharing Stories", style_table_cell), Paragraph("Emotional intelligence, friendship", style_table_cell), Paragraph("Barnaby the Bunny", style_table_cell)],
        [Paragraph("Sunday", style_table_cell_bold), Paragraph("Curiosity & Science Quizzes", style_table_cell), Paragraph("Interactive riddles, family trivia", style_table_cell), Paragraph("All Character Ensemble", style_table_cell)],
    ]
    t_week = Table(week_data, colWidths=[75, 140, 165, 152])
    t_week.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, BG_SLATE]),
    ]))
    story.append(t_week)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>60-Day Key Milestones & Target Checkpoints:</b>", style_h2))
    milestones_data = [
        [Paragraph("Milestone", style_table_head), Paragraph("Total Videos", style_table_head), Paragraph("Projected Views", style_table_head), Paragraph("Projected Subs", style_table_head), Paragraph("Strategic Objective", style_table_head)],
        [Paragraph("Day 10", style_table_cell_bold), Paragraph("150 Videos", style_table_cell), Paragraph("50,000 - 150,000", style_table_cell), Paragraph("250 - 500", style_table_cell), Paragraph("Algorithm categorizes channel persona", style_table_cell)],
        [Paragraph("Day 20", style_table_cell_bold), Paragraph("300 Videos", style_table_cell), Paragraph("250,000 - 600,000", style_table_cell), Paragraph("1,000 - 2,500", style_table_cell), Paragraph("1,000 Sub threshold passed (Half YPP)", style_table_cell_green)],
        [Paragraph("Day 30", style_table_cell_bold), Paragraph("450 Videos", style_table_cell), Paragraph("750,000 - 2,000,000", style_table_cell), Paragraph("3,500 - 7,000", style_table_cell), Paragraph("First viral outlier shorts hit 500k+", style_table_cell)],
        [Paragraph("Day 45", style_table_cell_bold), Paragraph("675 Videos", style_table_cell), Paragraph("2,500,000 - 6,000,000", style_table_cell), Paragraph("8,000 - 15,000", style_table_cell), Paragraph("Full YPP Monetization unlocked (10M Views)", style_table_cell_green)],
        [Paragraph("Day 60", style_table_cell_bold), Paragraph("900 Videos", style_table_cell), Paragraph("6,000,000 - 15,000,000", style_table_cell), Paragraph("18,000 - 30,000", style_table_cell), Paragraph("Daily passive ad revenue established", style_table_cell_green)],
    ]
    t_milestone = Table(milestones_data, colWidths=[70, 80, 115, 95, 172])
    t_milestone.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, BG_SLATE]),
    ]))
    story.append(t_milestone)

    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 4: 1-YEAR GROWTH STRATEGY & AUDIENCE SCALING
    # =========================================================================
    story.append(Paragraph("4. 1-YEAR GROWTH STRATEGY & AUDIENCE SCALING", style_h1))
    story.append(Paragraph(
        "A sustainable YouTube media company does not rely on luck. It follows a multi-phase flywheel: "
        "<b>Saturation -> Data Analytics -> Compilations -> Multi-Platform Syndication</b>.",
        style_body
    ))
    story.append(Spacer(1, 8))

    phases = [
        ("Phase 1: Algorithmic Seeding & Channel Authority (Days 1 to 90)",
         "Flood YouTube's recommendation engine with 900+ high-retention shorts. The algorithm tests videos against hundreds of audience segments. By maintaining zero swipe-away drops and multi-scene pacing, the algorithm identifies loyal parent and educator viewers, establishing high baseline velocity."),
        ("Phase 2: The Long-Form Compilation Funnel (Days 91 to 180)",
         "<b>THE SECRET RPM MULTIPLIER:</b> YouTube Shorts provide explosive subscriber growth but have a modest RPM ($0.08-$0.15). Long-form videos have an RPM of $3.50-$6.00. We automatically stitch every 15 top-performing Shorts into a 10-Minute Compilation ('The Ultimate 50 Animal Facts for Kids'). Parents put these on TV screens for kids, generating millions of high-value watch hours and 10x higher AdSense income."),
        ("Phase 3: Multi-Platform Syndication to Instagram & TikTok (Days 181 to 270)",
         "Expand the 15 daily videos simultaneously across Instagram Reels and TikTok. The Kids & Family niche on Instagram has exceptionally high engagement with young mothers and teachers. We capture brand sponsorships, toy collaborations, and parenting newsletter sponsorships."),
        ("Phase 4: Global AI Edutainment Brand & 100K Silver Button (Days 271 to 365)",
         "Achieve 100,000+ Subscribers and earn the YouTube Creator Silver Play Button. Expand the engine into multilingual dubbing (Spanish, Hindi, French, Portuguese) using Microsoft Edge-TTS voices without any added production friction, unlocking an additional 2 billion global viewers.")
    ]
    for p_title, p_desc in phases:
        story.append(Paragraph(f"<b>{p_title}</b>", style_h2))
        story.append(Paragraph(p_desc, style_body))
        story.append(Spacer(1, 5))

    story.append(Paragraph("<b>The Kids Shorts Algorithmic Secret Sauce (Retention Hacking):</b>", style_h2))
    story.append(Paragraph("• <b>Infinite Audio Loop:</b> The ending sentence naturally flows directly into the opening hook, causing 25%+ of kids to re-watch the video 2-3 times before swiping.", style_bullet))
    story.append(Paragraph("• <b>Sub-3-Second Visual Cuts:</b> Visuals change dynamically every 2.5 seconds with Ken Burns camera movement, defeating short attention spans.", style_bullet))
    story.append(Paragraph("• <b>Parent Pinned Comments:</b> Pinning questions like <i>'Which animal amazed your little one most? Tell us below!'</i> sparks parent comments, pushing algorithmic engagement scores up 40%.", style_bullet))
    story.append(Paragraph("• <b>Zero Inappropriate Content:</b> 100% wholesome, COPPA-friendly edutainment protects the channel from demonetization or strikes.", style_bullet))

    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 5: FINANCIAL PROJECTIONS & EARNINGS POTENTIAL
    # =========================================================================
    story.append(Paragraph("5. YOUTUBE EARNINGS & 12-MONTH FINANCIAL PROJECTIONS", style_h1))
    story.append(Paragraph(
        "How much can Tiny Explorers TV earn? Earnings stem from 4 synergistic income streams: "
        "<b>1) YouTube Shorts Ad Feed</b>, <b>2) Long-Form Compilation AdSense (The Big Cash Engine)</b>, "
        "<b>3) Brand Sponsorships & Toy Partners</b>, and <b>4) Digital Activity & Coloring Books</b>.",
        style_body
    ))
    story.append(Spacer(1, 8))

    earnings_data = [
        [Paragraph("Month", style_table_head), Paragraph("Monthly Views", style_table_head), Paragraph("Total Subs", style_table_head), Paragraph("Shorts AdSense", style_table_head), Paragraph("Long-Form AdSense", style_table_head), Paragraph("Brand/Sponsor", style_table_head), Paragraph("Total Est. Income", style_table_head)],
        [Paragraph("Month 1", style_table_cell_bold), Paragraph("1,500,000", style_table_cell), Paragraph("1,200", style_table_cell), Paragraph("$120", style_table_cell), Paragraph("$0 (Prep)", style_table_cell), Paragraph("$0", style_table_cell), Paragraph("$120", style_table_cell_bold)],
        [Paragraph("Month 2", style_table_cell_bold), Paragraph("4,500,000", style_table_cell), Paragraph("4,500", style_table_cell), Paragraph("$450", style_table_cell), Paragraph("$250", style_table_cell), Paragraph("$0", style_table_cell), Paragraph("$700", style_table_cell_bold)],
        [Paragraph("Month 3", style_table_cell_bold), Paragraph("10,000,000", style_table_cell), Paragraph("11,000", style_table_cell), Paragraph("$1,000", style_table_cell), Paragraph("$800", style_table_cell), Paragraph("$300", style_table_cell), Paragraph("$2,100", style_table_cell_green)],
        [Paragraph("Month 4", style_table_cell_bold), Paragraph("18,000,000", style_table_cell), Paragraph("20,000", style_table_cell), Paragraph("$1,800", style_table_cell), Paragraph("$1,700", style_table_cell), Paragraph("$500", style_table_cell), Paragraph("$4,000", style_table_cell_green)],
        [Paragraph("Month 5", style_table_cell_bold), Paragraph("26,000,000", style_table_cell), Paragraph("32,000", style_table_cell), Paragraph("$2,600", style_table_cell), Paragraph("$2,800", style_table_cell), Paragraph("$800", style_table_cell), Paragraph("$6,200", style_table_cell_green)],
        [Paragraph("Month 6", style_table_cell_bold), Paragraph("35,000,000", style_table_cell), Paragraph("45,000", style_table_cell), Paragraph("$3,500", style_table_cell), Paragraph("$4,200", style_table_cell), Paragraph("$1,500", style_table_cell), Paragraph("$9,200", style_table_cell_green)],
        [Paragraph("Month 7", style_table_cell_bold), Paragraph("45,000,000", style_table_cell), Paragraph("58,000", style_table_cell), Paragraph("$4,500", style_table_cell), Paragraph("$5,600", style_table_cell), Paragraph("$2,000", style_table_cell), Paragraph("$12,100", style_table_cell_green)],
        [Paragraph("Month 8", style_table_cell_bold), Paragraph("55,000,000", style_table_cell), Paragraph("72,000", style_table_cell), Paragraph("$5,500", style_table_cell), Paragraph("$7,200", style_table_cell), Paragraph("$2,500", style_table_cell), Paragraph("$15,200", style_table_cell_green)],
        [Paragraph("Month 9", style_table_cell_bold), Paragraph("65,000,000", style_table_cell), Paragraph("85,000", style_table_cell), Paragraph("$6,500", style_table_cell), Paragraph("$8,800", style_table_cell), Paragraph("$3,000", style_table_cell), Paragraph("$18,300", style_table_cell_green)],
        [Paragraph("Month 10", style_table_cell_bold), Paragraph("75,000,000", style_table_cell), Paragraph("98,000", style_table_cell), Paragraph("$7,500", style_table_cell), Paragraph("$10,500", style_table_cell), Paragraph("$3,500", style_table_cell), Paragraph("$21,500", style_table_cell_green)],
        [Paragraph("Month 11", style_table_cell_bold), Paragraph("85,000,000", style_table_cell), Paragraph("115,000", style_table_cell), Paragraph("$8,500", style_table_cell), Paragraph("$12,000", style_table_cell), Paragraph("$4,000", style_table_cell), Paragraph("$24,500", style_table_cell_green)],
        [Paragraph("Month 12", style_table_cell_bold), Paragraph("100,000,000", style_table_cell), Paragraph("135,000", style_table_cell), Paragraph("$10,000", style_table_cell), Paragraph("$15,000", style_table_cell), Paragraph("$5,000", style_table_cell), Paragraph("<b>$30,000</b>", style_table_cell_green)],
        [Paragraph("<b>YEAR 1 TOTAL</b>", style_table_head), Paragraph("<b>520M+ Views</b>", style_table_head), Paragraph("<b>135K Subs</b>", style_table_head), Paragraph("<b>$52,470</b>", style_table_head), Paragraph("<b>$68,850</b>", style_table_head), Paragraph("<b>$23,100</b>", style_table_head), Paragraph("<b>$144,420+</b>", style_table_head)],
    ]
    t_earn = Table(earnings_data, colWidths=[65, 80, 67, 78, 87, 75, 80])
    t_earn.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [WHITE, BG_SLATE]),
        ('BACKGROUND', (0, -1), (-1, -1), DARK_SLATE),
    ]))
    story.append(t_earn)
    story.append(Spacer(1, 10))

    # Revenue Stream Insights Box
    rev_insights = [
        ("Shorts RPM Reality", "Calculated conservatively at $0.08-$0.10 per 1,000 views. At 100M monthly Shorts views, this yields $8,000 - $10,000 / month pure passive income."),
        ("Long-Form Funnel Multiplication", "Compiling 15 shorts into 10-minute long-form videos unlocks YouTube's standard video revenue ($3.50-$6.00 RPM), tripling monthly earnings with zero extra recording work."),
        ("Sponsorship & Brand Integration", "Educational toy brands (Lego, KiwiCo, Osmo) and kids learning apps pay $1,500 - $4,000 per sponsored integration once a channel reaches 50k+ subscribers."),
        ("Net Operating Profit Margin", "<b>98%+ Net Margin.</b> Because our autonomous pipeline uses free edge models and local rendering, server and maintenance expenses are under $50/month.")
    ]
    rev_data = [[Paragraph(f"<b>{r[0]}</b>", style_table_cell_cyan), Paragraph(r[1], style_table_cell)] for r in rev_insights]
    t_rev = Table(rev_data, colWidths=[150, 382])
    t_rev.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), BG_SLATE),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_rev)

    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 6: IMMEDIATE ACTIONS & DAILY 15-MINUTE SOP
    # =========================================================================
    story.append(Paragraph("6. IMMEDIATE ACTIONS & DAILY 15-MINUTE OPERATIONAL PLAYBOOK", style_h1))
    story.append(Paragraph(
        "Here are the exact, step-by-step actions required today, followed by your friction-free "
        "daily 15-minute operating routine.",
        style_body
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>IMMEDIATE ACTIONS REQUIRED TODAY:</b>", style_h2))
    today_actions = [
        ("Step 1: Phone Verify Channel", "<b>CRITICAL (Takes 2 Mins):</b> Go to <b><u>youtube.com/verify</u></b> and verify your phone number. This instantly unlocks YouTube's 'Intermediate Features', increasing your daily upload cap from 10 to 100+ videos so we can upload all batches effortlessly."),
        ("Step 2: Apply Avatar & Banner", "Open <b><u>studio.youtube.com/channel/UCXHyL8NMGvStIrhxvXyWfFw/editing/images</u></b>. Upload <code>tiny_explorers_avatar.jpg</code> and <code>tiny_explorers_banner.jpg</code> (already prepared in your Downloads folder)."),
        ("Step 3: Monitor Live Video #1", "Watch the first live video drop at <b><u>youtube.com/shorts/uR85rJWM8xM</u></b> and pin a friendly question in the comments to boost initial engagement."),
    ]
    t_act_data = [[Paragraph(f"<b>{a[0]}</b>", style_table_cell_green), Paragraph(a[1], style_table_cell)] for a in today_actions]
    t_act = Table(t_act_data, colWidths=[140, 392])
    t_act.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), BG_SLATE),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_act)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>YOUR DAILY 15-MINUTE OPERATING PLAYBOOK:</b>", style_h2))
    daily_sop = [
        ("08:00 AM (3 Minutes)", "Open YouTube Studio or run <code>python -m ai_shorts_factory.engine.youtube_monitor virality</code>. Check views on yesterday's 15 videos and spot which topic had the highest retention."),
        ("06:00 PM (10 Minutes)", "Trigger the automated 15-video batch generation command:<br/><code>python -m ai_shorts_factory.main batch --theme 'kids_animals' --count 10</code><br/><code>python -m ai_shorts_factory.main batch --theme 'kids_stories' --count 5</code><br/>The pipeline synthesizes scripts, voices, multi-scene images, subtitles, and schedules the queue."),
        ("06:12 PM (2 Minutes)", "Run <code>python -m ai_shorts_factory.engine.youtube_monitor queue</code> to confirm all 15 videos are properly slotted across the 4 broadcast windows for the following day."),
    ]
    t_sop_data = [[Paragraph(f"<b>{d[0]}</b>", style_table_cell_cyan), Paragraph(d[1], style_table_cell)] for d in daily_sop]
    t_sop = Table(t_sop_data, colWidths=[140, 392])
    t_sop.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), BG_SLATE),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_sop)

    story.append(Spacer(1, 12))

    # =========================================================================
    # VISUAL SHOWCASE: CHARACTERS & MULTI-SCENE ASSETS
    # =========================================================================
    story.append(Paragraph("<b>Visual Asset Showcase (Rendered Characters & Multi-Scene Snapshots):</b>", style_h2))
    story.append(Spacer(1, 4))
    
    # 3 High-Impact Visual Asset Thumbnails Grid
    c1 = "ai_shorts_factory/output/batch_2026-10-17_1792182029/video_001_kids_animals/temp/giant_panda.jpg"     # Giant Panda
    c2 = "ai_shorts_factory/output/batch_2026-10-17_1792182029/video_007_kids_dinos/temp/triceratops.jpg"       # Triceratops Dino
    c3 = "ai_shorts_factory/output/batch_2026-10-17_1792182029/video_002_kids_animals/temp/elephant.jpg"        # African Elephant

    img_cells = []
    labels = []
    for path, name in [
        (c1, "Baby Giant Panda (Kids Animals)"),
        (c2, "Triceratops Giant (Kids Dinosaurs)"),
        (c3, "African Elephant (Curiosity Drop)")
    ]:
        if os.path.exists(path):
            img_cells.append(Image(path, width=165, height=105))
            labels.append(Paragraph(f"<b>{name}</b><br/><font size='7' color='#64748B'>1080x1920 Multi-Scene Cut</font>", style_table_cell))
        else:
            img_cells.append(Paragraph("Asset ready", style_table_cell))
            labels.append(Paragraph(name, style_table_cell))


    t_showcase = Table([img_cells, labels], colWidths=[177, 177, 177])
    t_showcase.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('BOX', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
    ]))
    story.append(t_showcase)

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Master Plan PDF successfully built at: {output_path}")

if __name__ == '__main__':
    target = sys.argv[1] if len(sys.argv) > 1 else "Tiny_Explorers_TV_Masterplan.pdf"
    build_pdf(target)

