#!/usr/bin/env python3
"""
LinkedIn PDF Carousel Maker
Generates crisp, high-converting 1080x1080 PDF document slides for LinkedIn.
"""

import os
import sys
import argparse
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

BG_COLOR = HexColor("#0B0F19")
CARD_BG = HexColor("#161F30")
BORDER_COLOR = HexColor("#2D3748")
ACCENT_COLOR = HexColor("#38BDF8")
TEXT_MAIN = HexColor("#F8FAFC")
TEXT_MUTED = HexColor("#94A3B8")
ACCENT_GREEN = HexColor("#34D399")

PAGE_SIZE = (540, 540)  # 1:1 square ratio (1080x1080 effective)

def draw_header_footer(c, current_slide, total_slides, author="Pradeep Thallapelly"):
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(ACCENT_COLOR)
    c.drawString(40, 500, "DATA ENGINEERING PLAYBOOK")
    
    c.setFont("Helvetica", 8)
    c.setFillColor(TEXT_MUTED)
    c.drawRightString(500, 500, f"{current_slide} / {total_slides}")
    
    c.setStrokeColor(BORDER_COLOR)
    c.setLineWidth(0.8)
    c.line(40, 490, 500, 490)
    
    # Footer
    c.line(40, 45, 500, 45)
    c.setFont("Helvetica-Bold", 8)
    c.setFillColor(TEXT_MUTED)
    c.drawString(40, 30, author)
    c.setFont("Helvetica", 8)
    c.drawRightString(500, 30, "Worldwide Remote • USD/EUR Contracts")

def create_carousel(slides, output_path="carousel.pdf", author="Pradeep Thallapelly"):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    c = canvas.Canvas(output_path, pagesize=PAGE_SIZE)
    total = len(slides)
    
    for idx, slide in enumerate(slides, 1):
        # Draw background
        c.setFillColor(BG_COLOR)
        c.rect(0, 0, 540, 540, fill=True, stroke=False)
        
        # Subtle card background
        c.setFillColor(CARD_BG)
        c.setStrokeColor(BORDER_COLOR)
        c.setLineWidth(1)
        c.roundRect(30, 20, 480, 500, 12, fill=True, stroke=True)
        
        draw_header_footer(c, idx, total, author)
        
        title = slide.get("title", "")
        subtitle = slide.get("subtitle", "")
        points = slide.get("points", [])
        callout = slide.get("callout", "")
        is_cover = slide.get("is_cover", False)
        is_cta = slide.get("is_cta", False)
        
        if is_cover:
            # Cover Slide Design
            c.setFont("Helvetica-Bold", 24)
            c.setFillColor(TEXT_MAIN)
            words = title.split()
            lines = []
            curr = []
            for w in words:
                curr.append(w)
                if len(" ".join(curr)) > 24:
                    lines.append(" ".join(curr[:-1]))
                    curr = [w]
            if curr:
                lines.append(" ".join(curr))
                
            y = 360
            for line in lines:
                c.drawString(50, y, line)
                y -= 32
                
            y -= 10
            c.setFont("Helvetica-Bold", 13)
            c.setFillColor(ACCENT_COLOR)
            c.drawString(50, y, subtitle)
            
            # Big feature box
            y -= 40
            c.setFillColor(HexColor("#1E293B"))
            c.roundRect(50, y - 70, 440, 80, 8, fill=True, stroke=False)
            c.setFont("Helvetica", 11)
            c.setFillColor(TEXT_MAIN)
            c.drawString(65, y - 25, "• Proven architectural blueprint for legacy-to-cloud migrations")
            c.drawString(65, y - 48, "• Eliminates schema drift with AI Agent reconciliation")
            
            # Swipe prompt
            c.setFont("Helvetica-Bold", 11)
            c.setFillColor(ACCENT_GREEN)
            c.drawString(50, 75, "👉 SWIPE TO UNPACK THE STEP-BY-STEP BLUEPRINT")
            
        elif is_cta:
            # Final CTA slide
            c.setFont("Helvetica-Bold", 22)
            c.setFillColor(TEXT_MAIN)
            c.drawString(50, 360, title or "Summary & Action")
            
            y = 310
            for pt in points:
                c.setFont("Helvetica", 11)
                c.setFillColor(TEXT_MAIN)
                c.drawString(60, y, f"✔  {pt}")
                y -= 26
                
            y -= 20
            c.setFillColor(HexColor("#1E293B"))
            c.roundRect(50, y - 90, 440, 95, 8, fill=True, stroke=False)
            c.setFont("Helvetica-Bold", 12)
            c.setFillColor(ACCENT_COLOR)
            c.drawString(65, y - 25, "Looking for Senior Data Engineering execution?")
            c.setFont("Helvetica", 10)
            c.setFillColor(TEXT_MAIN)
            c.drawString(65, y - 48, "• Available for Worldwide Remote (USD/EUR Contracts)")
            c.drawString(65, y - 68, "• Full UK/EU & 4-5 hrs US Eastern Timezone Overlap")
            
            c.setFont("Helvetica-Bold", 11)
            c.setFillColor(ACCENT_GREEN)
            c.drawString(50, 75, "💬 SAVE THIS POST & DM ME FOR ARCHITECTURAL CONSULTING")
            
        else:
            # Standard Content Slide
            c.setFont("Helvetica-Bold", 18)
            c.setFillColor(TEXT_MAIN)
            c.drawString(50, 440, title)
            
            if subtitle:
                c.setFont("Helvetica-Bold", 11)
                c.setFillColor(ACCENT_COLOR)
                c.drawString(50, 418, subtitle)
                
            y = 380
            for pt in points:
                c.setFont("Helvetica-Bold", 11)
                c.setFillColor(TEXT_MAIN)
                # Bullet
                c.setFillColor(ACCENT_COLOR)
                c.drawString(50, y, "▸")
                c.setFillColor(TEXT_MAIN)
                c.drawString(66, y, pt)
                y -= 28
                
            if callout:
                y -= 15
                c.setFillColor(HexColor("#0F172A"))
                c.setStrokeColor(BORDER_COLOR)
                c.roundRect(50, y - 75, 440, 80, 6, fill=True, stroke=True)
                c.setFont("Helvetica-Bold", 10)
                c.setFillColor(ACCENT_GREEN)
                c.drawString(65, y - 22, "ENGINEERING RULE:")
                c.setFont("Helvetica", 9.5)
                c.setFillColor(TEXT_MUTED)
                # split callout if long
                callout_words = callout.split()
                c1 = " ".join(callout_words[:12])
                c2 = " ".join(callout_words[12:])
                c.drawString(65, y - 42, c1)
                if c2:
                    c.drawString(65, y - 58, c2)

        c.showPage()
        
    c.save()
    print(f"Successfully generated {output_path} ({total} slides)")

if __name__ == "__main__":
    demo_slides = [
        {
            "title": "How We Cut Migration Time by 30% from Qlik to Databricks",
            "subtitle": "Without Breaking Financial Reporting SLAs",
            "is_cover": True
        },
        {
            "title": "Step 1: The Hidden Logic Trap",
            "subtitle": "Why 80% of BI migrations fail on Day 1",
            "points": [
                "Qlik load scripts hide business logic that does not exist in source SQL.",
                "Writing queries from scratch results in 15-20% revenue discrepancies.",
                "Solution: Extract existing QVD load logic before touching dbt models."
            ],
            "callout": "Never let business analysts test in Excel. Write automated dbt schema tests before modifying transformations."
        },
        {
            "title": "Step 2: Layered dbt Architecture",
            "subtitle": "Staging -> Intermediate -> Marts",
            "points": [
                "Staging: 1:1 view on raw Databricks tables with standardized column names.",
                "Intermediate: Reusable business joins and dimensional lookups.",
                "Marts: Pre-aggregated fact tables with incremental loading strategies."
            ],
            "callout": "Incremental loads reduced our daily cluster compute costs by 40% on Databricks."
        },
        {
            "title": "Step 3: AI-Assisted Reconciliation",
            "subtitle": "Catching 100% of data variance with MCP Agents",
            "points": [
                "Built an automated agent to compare legacy QVD outputs with Delta tables.",
                "Caught subtle rounding and timezone discrepancies automatically.",
                "Eliminated 100+ hours of manual validation spreadsheets."
            ],
            "callout": "AI should not generate untested SQL; it should actively police and reconcile data drift."
        },
        {
            "title": "Key Takeaways & Production Results",
            "points": [
                "30% reduction in query response time across 100+ dashboards.",
                "20% reduction in enterprise data redundancy.",
                "Zero production downtime during legacy BI cutover."
            ],
            "is_cta": True
        }
    ]
    
    out = "/home/upc/every_thing_claude/GlobalCareer-AI-Engine/data/qlik_to_databricks_carousel.pdf"
    create_carousel(demo_slides, out)
