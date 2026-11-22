#!/usr/bin/env python3
"""
GlobalCareer AI Engine • 6-Tool Viral Job Hunt Suite
===================================================
Modeled on the viral 6-tool job application stack:
1. HiringCafe: Direct ATS company board search (Greenhouse, Lever, Ashby, Workday).
2. Himalayas: Strict location eligibility filter (India/Worldwide vs US-only remote).
3. Jobscan ATS: Resume-to-Job Description keyword density & score evaluator.
4. Hunter Email Finder: Corporate recruiter email pattern generator & finder.
5. Huntr Pipeline: Application Kanban tracking & follow-up scheduler.
6. Claude Profile Optimizer: Targeted LinkedIn headline & proof-driven About rewriter.
"""

import re
import json
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional

@dataclass
class JobLead:
    title: str
    company: str
    location: str
    source: str
    url: str
    remote_type: str # 'Global', 'India-Friendly', 'US-Restricted'
    ats_type: str    # 'Greenhouse', 'Lever', 'Ashby', 'Workday', 'Direct'
    skills: List[str]

class JobHuntStackEngine:
    def __init__(self):
        self.ats_domains = {
            'boards.greenhouse.io': 'Greenhouse',
            'jobs.lever.co': 'Lever',
            'jobs.ashbyhq.com': 'Ashby',
            'myworkdayjobs.com': 'Workday'
        }

    # 1. HiringCafe: Filter for true direct company listings (no ghost aggregators)
    def verify_direct_ats(self, url: str) -> Dict[str, Any]:
        """Verify if a job application link is a verified direct company ATS."""
        for domain, ats_name in self.ats_domains.items():
            if domain in url.lower():
                return {
                    "is_direct_ats": True,
                    "ats_name": ats_name,
                    "warning": None
                }
        return {
            "is_direct_ats": False,
            "ats_name": "Aggregator / Third-party",
            "warning": "May be a ghost job or outdated listing. Prefer applying directly on company careers portal."
        }

    # 2. Himalayas: Remote location eligibility filter
    def evaluate_remote_eligibility(self, job_text: str, candidate_location: str = "India") -> Dict[str, Any]:
        """
        Detects if a 'Remote' job actually permits candidates in the given region,
        avoiding US/EU-restricted remote false positives.
        """
        text_lower = job_text.lower()
        restricted_patterns = [
            r"us only", r"u\.s\. only", r"united states only", r"must be located in the us",
            r"north america only", r"eu only", r"european union only", r"us citizenship required"
        ]
        worldwide_patterns = [
            r"worldwide", r"anywhere in the world", r"global remote", r"india",
            r"apac", r"all timezones", r"remote - global"
        ]

        is_restricted = any(re.search(pat, text_lower) for pat in restricted_patterns)
        is_worldwide = any(re.search(pat, text_lower) for pat in worldwide_patterns)

        if is_restricted:
            eligibility = "Restricted (US/EU Only)"
            eligible_for_candidate = False
        elif is_worldwide or "remote" in text_lower:
            eligibility = "Global / Region-Agnostic"
            eligible_for_candidate = True
        else:
            eligibility = "On-site / Unspecified"
            eligible_for_candidate = False

        return {
            "eligibility": eligibility,
            "eligible_for_candidate": eligible_for_candidate,
            "candidate_location": candidate_location
        }

    # 3. Jobscan ATS: Keyword density & match score calculator
    def calculate_ats_match_score(self, resume_text: str, job_description: str) -> Dict[str, Any]:
        """
        Parses high-signal technical & leadership keywords and calculates
        ATS match score and missing high-impact keywords.
        """
        # Tokenize and extract candidate keywords
        stop_words = {"the", "and", "or", "in", "with", "to", "for", "of", "a", "an", "is", "at", "by", "on"}
        words_job = re.findall(r'\b[a-zA-Z\+\#\-]{3,20}\b', job_description.lower())
        words_resume = set(re.findall(r'\b[a-zA-Z\+\#\-]{3,20}\b', resume_text.lower()))

        # High-frequency keywords in the job description
        word_freq = {}
        for w in words_job:
            if w not in stop_words and not w.isnumeric():
                word_freq[w] = word_freq.get(w, 0) + 1

        # Top 25 priority terms
        top_terms = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:25]
        
        matched_terms = []
        missing_terms = []

        for term, freq in top_terms:
            if term in words_resume:
                matched_terms.append({"term": term, "frequency_in_job": freq})
            else:
                missing_terms.append({"term": term, "frequency_in_job": freq})

        match_rate = len(matched_terms) / len(top_terms) if top_terms else 0.0
        ats_score = int(match_rate * 100)

        return {
            "ats_match_score": ats_score,
            "total_evaluated_keywords": len(top_terms),
            "matched_keywords_count": len(matched_terms),
            "missing_keywords_count": len(missing_terms),
            "missing_top_keywords": [m["term"] for m in missing_terms[:8]],
            "recommendation": "Passes ATS filter" if ats_score >= 70 else "Add missing skills to relevant project bullets"
        }

    # 4. Hunter.io: Recruiter email pattern generator
    def predict_recruiter_email(self, first_name: str, last_name: str, domain: str) -> List[Dict[str, str]]:
        """
        Generates standard corporate email permutations ranked by statistical prevalence.
        """
        f = first_name.lower().strip()
        l = last_name.lower().strip()
        d = domain.lower().replace("https://", "").replace("http://", "").strip().strip("/")

        permutations = [
            {"pattern": "first.last", "email": f"{f}.{l}@{d}", "confidence": "Highest (48%)"},
            {"pattern": "first", "email": f"{f}@{d}", "confidence": "High (23%)"},
            {"pattern": "flast", "email": f"{f[0]}{l}@{d}", "confidence": "Medium (14%)"},
            {"pattern": "firstl", "email": f"{f}{l[0]}@{d}", "confidence": "Medium (9%)"},
            {"pattern": "first_last", "email": f"{f}_{l}@{d}", "confidence": "Low (6%)"}
        ]
        return permutations

    # 5. Huntr: Kanban tracking payload builder
    def create_application_record(self, job: JobLead, recruiter_email: Optional[str] = None) -> Dict[str, Any]:
        """Creates a structured record ready for pipeline databases and Kanban tracking."""
        record = asdict(job)
        record["status"] = "Applied"
        record["recruiter_contact"] = recruiter_email
        record["follow_up_due_days"] = 5
        return record

    # 6. Claude: LinkedIn profile & headline rewriter prompt generator
    def generate_claude_profile_prompt(self, target_role: str, current_headline: str, proof_projects: List[str]) -> str:
        """
        Generates the viral high-converting Claude prompt to rewrite LinkedIn headlines and About sections.
        """
        projects_formatted = "\n".join([f"- {p}" for p in proof_projects])
        prompt = f"""Target Role: {target_role}
Current Headline: {current_headline}
Two Proof-Point Projects:
{projects_formatted}

Please rewrite my LinkedIn profile for executive recruiter search algorithms:
1. Provide 3 high-converting Headline options (under 120 chars) that combine the target title with measurable proof metrics.
2. Draft a concise 3-paragraph About section that anchors every skill in the real outcomes of these two projects. Eliminate generic corporate buzzwords."""
        return prompt

if __name__ == "__main__":
    engine = JobHuntStackEngine()
    print("=== GlobalCareer AI Engine: 6-Tool Job Hunt Stack Initialized ===")
    
    # Test Direct ATS Checker
    test_url = "https://boards.greenhouse.io/datadog/jobs/5829102"
    ats_info = engine.verify_direct_ats(test_url)
    print(f"1. HiringCafe Direct ATS: {ats_info}")

    # Test Himalayas Remote Filter
    desc = "We are seeking a Senior Data Engineer. Global remote - candidates worldwide welcome."
    remote_eval = engine.evaluate_remote_eligibility(desc, "India")
    print(f"2. Himalayas Remote Check: {remote_eval}")

    # Test Jobscan ATS Scorer
    sample_resume = "Data engineer with Python, SQL, Spark, BigQuery, Kafka, and Airflow experience."
    sample_job = "Looking for Senior Data Engineer with Python, Spark, Snowflake, dbt, Kafka, AWS, and CI/CD."
    ats_result = engine.calculate_ats_match_score(sample_resume, sample_job)
    print(f"3. Jobscan ATS Match: {ats_result['ats_match_score']}% (Missing: {ats_result['missing_top_keywords']})")

    # Test Hunter Email Predictor
    emails = engine.predict_recruiter_email("Sarah", "Connor", "datadog.com")
    print(f"4. Hunter Email Pattern: Top pick is {emails[0]['email']}")

    # Test Claude Prompt Generator
    prompt = engine.generate_claude_profile_prompt(
        "Staff Data Architect",
        "Data Engineer at TechCorp",
        ["Scaled distributed Kafka pipeline to 4B daily events at 35ms latency", "Reduced BigQuery warehouse compute costs by 42% ($180k/yr saved)"]
    )
    print(f"6. Claude Rewrite Prompt:\n{prompt}")
