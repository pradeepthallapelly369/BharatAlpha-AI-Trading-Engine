---
name: li-carousel-builder
description: >-
  Generate copy and automatically compile professional 1080x1080 PDF document carousels
  for LinkedIn using ReportLab. Perfect for technical case studies, architectural blueprints,
  and migration war stories that recruiters bookmark and share.
  Use when the user asks to create a LinkedIn carousel, document post, PDF slide deck,
  or visual technical breakdown.
---

# li-carousel-builder

Compiles high-retention 1080x1080 LinkedIn PDF carousels that drive 3-5x the algorithm reach
of text posts by increasing dwell time.

## Why Carousels Convert Recruiters

Technical recruiters and Engineering Managers scan LinkedIn quickly. A text post is easy
to scroll past, but a high-contrast dark-mode slide deck showing:
1. Clear system architecture
2. Concrete migration metrics (e.g. 30% query latency cut)
3. Step-by-step problem -> solution -> code pattern
immediately proves senior engineering capability.

## Slide Structure Template (5-7 Slides)

- **Slide 1 (The Cover)**: Big bold hook headline + subtitle + author credential + "SWIPE 👉" prompt.
- **Slide 2 (The Hidden Problem)**: The real engineering obstacle most teams miss.
- **Slide 3 (The Architectural Pattern)**: Diagram or layered methodology (e.g. dbt staging/intermediate/marts).
- **Slide 4 (The Technical Fix)**: Concrete technical code/query rule or AI-agent automated validation.
- **Slide 5 (The Production Results)**: Real benchmark numbers (30% latency cut, 20% redundancy reduction).
- **Slide 6 (The Call to Action)**: Connect for remote USD/EUR contracts or senior architecture consulting.

## Generating the PDF

Run the automated generator script:

```bash
/home/upc/every_thing_claude/GlobalCareer-AI-Engine/venv/bin/python /home/upc/every_thing_claude/GlobalCareer-AI-Engine/engine/linkedin_carousel_maker.py
```

The generated PDF can be uploaded directly to LinkedIn as a **Document Post** with a companion post written via `/li-post`.
