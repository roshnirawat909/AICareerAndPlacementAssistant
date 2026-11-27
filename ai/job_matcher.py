import re

JOB_LIBRARY = [
    {
        "title": "Junior Data Analyst",
        "company": "AnalyticsWorks",
        "location": "Remote",
        "required_skills": ["python", "sql", "excel", "statistics", "reporting"],
    },
    {
        "title": "Python Backend Developer",
        "company": "CodeCraft",
        "location": "Bengaluru",
        "required_skills": ["python", "sql", "api", "django", "flask", "database"],
    },
    {
        "title": "Frontend Developer",
        "company": "UI Launch",
        "location": "Hyderabad",
        "required_skills": ["html", "css", "javascript", "react", "ui"],
    },
    {
        "title": "AI/ML Engineer Intern",
        "company": "Insight Labs",
        "location": "Remote",
        "required_skills": ["python", "machine learning", "pandas", "numpy", "model"],
    },
    {
        "title": "Product Analyst",
        "company": "Growth Metrics",
        "location": "Pune",
        "required_skills": ["sql", "analytics", "excel", "reporting", "product"],
    },
]


def _normalize(skills):
    result = []
    for skill in skills or []:
        text = re.sub(r"[^a-zA-Z0-9\s+-]", "", str(skill)).strip().lower()
        if text:
            result.append(text)
    return result


def match_jobs_for_profile(profile_skills, limit=3):
    normalized_user_skills = set(_normalize(profile_skills))
    matches = []

    for job in JOB_LIBRARY:
        required = set(_normalize(job["required_skills"]))
        overlap = required & normalized_user_skills
        match_percentage = round((len(overlap) / max(len(required), 1)) * 100)
        if match_percentage <= 0:
            continue
        matches.append({
            "title": job["title"],
            "company": job["company"],
            "location": job["location"],
            "match_percentage": match_percentage,
            "required_skills": job["required_skills"],
            "match_summary": f"Strong overlap with your skills: {', '.join(sorted(overlap)[:3]) or 'core fundamentals'}.",
        })

    matches.sort(key=lambda item: item["match_percentage"], reverse=True)
    return matches[:limit]
