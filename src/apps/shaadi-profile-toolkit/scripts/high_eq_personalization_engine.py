#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deep High-EQ Hyper-Personalization Engine for Shaadi.com Outreach
- Dynamically customizes per candidate based on:
  1. Recipient Persona (Candidate / Parents / Sibling)
  2. Specific Career, Domain, and Organization
  3. Specific College / University Alma Mater
  4. Location / Global Roots & Cultural Heritage (Telugu / Hometown)
  5. Bio Reflection (extracts values, aspirations, hobbies from About_Me)
  6. Pradeep's Grounded Profile (Senior Data Architect & AI Engineering Lead, Remote, Traditional values)
- Enforces STRICT NO NAMASTE rule
- Zero generic boilerplate: every single message feels written specifically for that person
"""

import re

def clean_first_name(raw_name):
    if not raw_name:
        return ''
    s = str(raw_name).strip()
    s = re.sub(r'\(.*?\)', '', s).strip()
    if not s or any(ch.isdigit() for ch in s):
        return ''
    if s.upper().startswith(('SH', 'ISH', 'NSH', 'CSH', 'TSH', 'VSH', 'OSH', 'MSH', 'KSH', 'BSH', 'DSH', 'FSH', 'GSH', 'HSH', 'JSH', 'LSH', 'QSH', 'RSH', 'SSH', 'USH', 'WSH', 'XSH', 'YSH', 'ZSH')):
        return ''
    words = s.split()
    if words and words[0].lower().rstrip('.') in ['dr', 'er', 'prof', 'ms', 'mrs', 'miss']:
        words = words[1:]
    if not words:
        return ''
    role_keywords = {
        'developer', 'programmer', 'engineer', 'doctor', 'officer', 'executive', 
        'manager', 'specialist', 'analyst', 'architect', 'consultant', 'designer', 
        'scientist', 'professional', 'candidate', 'member', 'profile', 'user',
        'accountant', 'professor', 'lead', 'working', 'not', 'lawyer', 'advocate',
        'dentist', 'admin', 'supervisor', 'graduate', 'student'
    }
    if any(w.lower() in role_keywords for w in words):
        return ''
    first = words[0].strip('.,- ')
    if len(first) < 2 or first.lower() in role_keywords:
        return ''
    return first.capitalize()

def clean_occupation(occ):
    if not occ: return ''
    occ = re.sub(r'\(.*?\)', '', occ).strip()
    if any(k in occ.lower() for k in ['not working', 'non working', 'unemployed', 'homemaker', 'seeking job', 'looking for job', 'none', 'null', 'others', 'other']):
        return ''
    if 'Software Developer / Programmer' in occ: return 'Software Developer'
    if 'Sr. Manager / Manager' in occ: return 'Senior Manager'
    if 'Consultant / Supervisor / Team Leads' in occ: return 'Management Consultant'
    if 'Mechanical / Production Engineer' in occ: return 'Mechanical Engineer'
    if 'Software Professional' in occ: return 'Software Engineer'
    if ' / ' in occ: occ = occ.split(' / ')[0].strip()
    return occ

def clean_college(col):
    if not col: return ''
    col = col.replace('null', '').replace('None', '').strip()
    if '|' in col:
        parts = [p.strip() for p in col.split('|') if p.strip()]
        col = parts[0] if parts else ''
    col = re.sub(r'\s+', ' ', col).strip()
    return col

def a_or_an(word):
    if not word: return ''
    return 'an' if word[0].lower() in 'aeiou' else 'a'

def extract_bio_theme(about_text, is_self=True):
    if not about_text: return None
    t = about_text.lower()
    
    pronoun = "your" if is_self else "her"
    
    if any(k in t for k in ['optimistic', 'cheerful', 'positive', 'joyful', 'bubbly']):
        return f"{pronoun} optimistic and cheerful spirit that reflects so warmly"
    if any(k in t for k in ['ambitious', 'driven', 'career-oriented', 'passionate about work', 'goals']):
        return f"{pronoun} drive, career dedication, and ambition"
    if any(k in t for k in ['simple', 'grounded', 'down to earth', 'humble', 'values']):
        return f"{pronoun} grounded, down-to-earth nature and respect for core values"
    if any(k in t for k in ['traditional', 'family values', 'culture', 'close-knit', 'respectful']):
        return f"{pronoun} deep appreciation for family traditions, culture, and mutual harmony"
    if any(k in t for k in ['music', 'classical', 'singing', 'dance', 'kathak', 'bharatanatyam']):
        return f"{pronoun} creative sensibilities and artistic passion"
    if any(k in t for k in ['travel', 'explore', 'wanderlust', 'adventure', 'mountains', 'beaches', 'nature']):
        return f"{pronoun} genuine love for travel, discovering new cultures, and exploring the outdoors"
    if any(k in t for k in ['reading', 'books', 'literature', 'learning', 'curious']):
        return f"{pronoun} intellectual curiosity, thoughtful depth, and love for reading"
    if any(k in t for k in ['fitness', 'yoga', 'running', 'gym', 'health', 'badminton', 'sports']):
        return f"{pronoun} active, disciplined, and wellness-focused lifestyle"
    if any(k in t for k in ['empathy', 'kind', 'caring', 'compassionate', 'warm']):
        return f"{pronoun} warmth, empathy, and genuine kindness"
    return None

def extract_career_hook(occ, comp, edu):
    combo = f"{occ} {comp} {edu}".lower()
    if any(k in combo for k in ['doctor', 'physician', 'surgeon', 'mbbs', 'md', 'dentist', 'bds', 'pediatrician', 'radiologist', 'pharma']):
        return "The compassion, clinical dedication, and resilience demanded by a career in healthcare is something I hold in the highest personal regard."
    if any(k in combo for k in ['lawyer', 'advocate', 'legal', 'law', 'llb', 'llm', 'judiciary']):
        return "Building a legal foundation demands sharp analytical clarity, intellectual depth, and integrity—qualities I deeply admire."
    if any(k in combo for k in ['ca', 'chartered', 'finance', 'banking', 'investment', 'audit', 'tax', 'analyst', 'cpa']):
        return "Mastering financial strategy and fiscal leadership requires immense discipline, diligence, and precision, which genuinely stood out."
    if any(k in combo for k in ['ux', 'ui', 'designer', 'product designer', 'creative', 'architect']):
        return "Working at the intersection of human empathy, visual craftsmanship, and real-world problem solving is a discipline I truly appreciate."
    if any(k in combo for k in ['founder', 'entrepreneur', 'director', 'business owner', 'cxo', 'leadership']):
        return "Spearheading an enterprise takes bold vision, resilience, and independent leadership that I have immense respect for."
    if any(k in combo for k in ['professor', 'scientist', 'researcher', 'academic', 'faculty', 'phd']):
        return "A commitment to higher academic inquiry, intellectual rigor, and knowledge creation is something I deeply value."
    if any(k in combo for k in ['not working', 'non working', 'homemaker', 'seeking job', 'none']):
        return "A grounded foundation in education, cultured family values, and humility are qualities I hold in the highest personal regard."
    if any(k in combo for k in ['not working', 'non working', 'homemaker', 'seeking job', 'none']):
        return "A grounded foundation in education, cultured family values, and humility are qualities I hold in the highest personal regard."
    if any(k in combo for k in ['software', 'developer', 'engineer', 'tech', 'data', 'cloud', 'ai', 'devops', 'product manager']):
        return "Coming from an enterprise technology architecture background myself, I truly respect the dedication and creative problem-solving that engineering demands."
    return "Your focused professional trajectory and commitment to excellence in your field genuinely stood out."

def generate_high_eq_personalized_note(c):
    raw_name = c.get('Name') or c.get('Full_Name') or ''
    first_name = clean_first_name(raw_name) or clean_first_name(c.get('First_Name')) or ''
    
    mb = str(c.get('Managed_By') or c.get('managed_by') or '').lower()
    about = c.get('About_Me') or ''
    occ = c.get('Occupation') or ''
    comp = c.get('Company') or ''
    edu = c.get('Education') or ''
    college = c.get('College') or ''
    city = c.get('City') or c.get('Location') or ''
    country = c.get('Country') or ''
    mt = c.get('Mother_Tongue') or ''
    native = c.get('Native_Place') or ''

    loc_parts = [p for p in [city, country] if p and p.lower() not in ['other', 'null', 'none']]
    loc_str = ", ".join(loc_parts)

    edu_clean = edu.replace('Graduate', '').replace('null', '').strip()
    occ_clean = clean_occupation(occ)
    college_clean = clean_college(college)
    article = a_or_an(occ_clean)

    career_hook = extract_career_hook(occ, comp, edu)

    telugu_touch = ""
    if 'telugu' in mt.lower() or 'andhra' in native.lower() or 'telangana' in native.lower():
        telugu_touch = " Being from a traditional Telugu family myself, it is wonderful to see our shared cultural roots."

    # 1. PARENT / FAMILY PERSONA
    if 'parent' in mb or 'guardian' in mb:
        target_daughter = f"{first_name}'s" if first_name else "your daughter's"
        bio_theme = extract_bio_theme(about, is_self=False)
        bio_praise = f" What particularly resonated is {bio_theme}." if bio_theme else ""

        if occ_clean and college_clean:
            role_desc = f"her journey as {article} {occ_clean} and her education from {college_clean}"
        elif occ_clean and loc_str:
            role_desc = f"her work as {article} {occ_clean} in {loc_str}"
        elif occ_clean:
            role_desc = f"her professional journey as {article} {occ_clean}"
        elif edu_clean:
            role_desc = f"her educational background in {edu_clean}"
        else:
            role_desc = "her admirable personal and professional journey"

        p1 = "Hello Uncle & Aunty,"
        p2 = f"I came across {target_daughter} profile and was genuinely impressed learning about {role_desc}.{bio_praise}"
        p3 = f"A brief background about myself: I am Pradeep (30, 6ft tall, Senior Data Architect & AI Engineering Lead, working remotely for an enterprise technology firm based in Hyderabad). Hailing from a cultured family, we hold deep regard for traditional values, mutual respect, humility, and family harmony.{telugu_touch}"
        p4 = f"{career_hook}"
        p5 = "Our family would consider it a sincere privilege to connect with yours, share complete family biodata and horoscope details, and explore if our family values could be a harmonious match."
        note = "\n\n".join([p1, p2, p3, p4, p5])

    # 2. SIBLING PERSONA
    elif 'sibling' in mb or 'brother' in mb or 'sister' in mb:
        target_sister = f"your sister {first_name}'s" if first_name else "your sister's"
        bio_theme = extract_bio_theme(about, is_self=False)
        bio_praise = f" What particularly stood out is {bio_theme}." if bio_theme else ""

        if occ_clean and college_clean:
            role_desc = f"her journey as {article} {occ_clean} and her education from {college_clean}"
        elif occ_clean and loc_str:
            role_desc = f"her work as {article} {occ_clean} in {loc_str}"
        elif occ_clean:
            role_desc = f"her professional journey as {article} {occ_clean}"
        elif edu_clean and loc_str:
            role_desc = f"her educational background in {edu_clean} in {loc_str}"
        elif edu_clean:
            role_desc = f"her educational background in {edu_clean}"
        else:
            role_desc = "her grounded perspective and admirable journey"

        p1 = f"Hello, I came across {target_sister} profile on Shaadi.com,"
        p2 = f"I was really inspired learning about {role_desc}.{bio_praise}"
        p3 = f"A brief introduction: I am Pradeep (30, 6ft tall, Senior Data Architect & AI Engineering Lead based in Hyderabad, working remotely). Our family holds deep regard for grounded values, mutual respect, and close family bonds.{telugu_touch}"
        p4 = f"{career_hook}"
        p5 = "If you feel our profiles and family values align well, we would love to connect and share complete family biodata to take the conversation forward!"
        note = "\n\n".join([p1, p2, p3, p4, p5])

    # 3. SELF / CANDIDATE PERSONA
    else:
        salutation = f"Hi {first_name}," if first_name else "Hello,"
        bio_theme = extract_bio_theme(about, is_self=True)
        bio_praise = f" I especially appreciated reading about {bio_theme}." if bio_theme else ""

        if occ_clean and college_clean:
            role_desc = f"your journey as {article} {occ_clean} and your education from {college_clean}"
        elif occ_clean and loc_str:
            role_desc = f"your work as {article} {occ_clean} in {loc_str}"
        elif occ_clean:
            role_desc = f"your professional journey as {article} {occ_clean}"
        elif edu_clean:
            role_desc = f"your educational background in {edu_clean}"
        else:
            role_desc = "your perspective and background"

        p1 = f"{salutation}"
        p2 = f"I came across your profile and was genuinely drawn to your perspective. Learning about {role_desc} is truly admirable.{bio_praise}"
        p3 = f"A brief introduction about me: I am Pradeep, working as a Senior Data Architect & AI Systems Lead in Hyderabad (100% remote for an enterprise tech firm). I hold deep respect for ambitious, thoughtful women and believe deeply in open communication, mutual respect, and shared intellectual and personal growth.{telugu_touch}"
        p4 = f"{career_hook}"
        p5 = "If you feel our life values, wavelengths, and outlook align, I would be delighted to connect, chat, and get to know each other better."
        note = "\n\n".join([p1, p2, p3, p4, p5])

    # STRICT ANTI-NAMASTE AUDIT
    note = re.sub(r'\b(namaste|namasthe)\b Uncle & Aunty', 'Hello Uncle & Aunty', note, flags=re.IGNORECASE)
    note = re.sub(r'\b(namaste|namasthe)\b', 'Hello', note, flags=re.IGNORECASE)
    assert 'namaste' not in note.lower() and 'namasthe' not in note.lower(), "FATAL: Namaste detected!"

    return note
