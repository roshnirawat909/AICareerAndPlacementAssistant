import os

from utils.pdf_parser import extract_pdf_text, extract_resume_fields
from ai.prompts import RESUME_ANALYSIS_PROMPT
from ai.groq_client import run_groq_prompt

ROLE_SKILLS = {
    "Software Engineer": ["Python", "JavaScript", "SQL", "Git", "Docker", "Algorithms", "Data Structures"],
    "Data Analyst": ["SQL", "Python", "Excel", "Power BI", "Pandas", "Statistics"],
    "Data Scientist": ["Python", "Machine Learning", "Pandas", "NumPy", "SQL", "Statistics"],
    "Frontend Developer": ["JavaScript", "React", "HTML", "CSS", "Git", "UI Design"],
    "Backend Developer": ["Python", "SQL", "APIs", "Docker", "Git", "Node.js"],
}


def _fallback_resume_analysis(resume_text: str, resume_fields: dict):
    text_lower = (resume_text or "").lower()
    skills_detected = resume_fields.get("skills_detected", [])

    extra_keywords = {
        "Python": ["python", "flask", "django", "pandas", "numpy"],
        "SQL": ["sql", "database", "postgres", "mysql"],
        "JavaScript": ["javascript", "react", "node.js", "nodejs", "frontend"],
        "HTML": ["html", "css", "web development"],
        "Machine Learning": ["machine learning", "ml", "ai", "model", "classification", "regression"],
        "Data Analysis": ["data analysis", "dashboard", "power bi", "excel", "analytics"],
        "Git": ["git", "github", "version control"],
        "Docker": ["docker", "containerization", "kubernetes"],
    }

    for skill, keywords in extra_keywords.items():
        if skill not in skills_detected and any(keyword in text_lower for keyword in keywords):
            skills_detected.append(skill)

    if not skills_detected:
        skills_detected = ["Communication", "Problem Solving", "Project Work"]

    recommended_roles = []
    role_scores = []
    for role, expected_skills in ROLE_SKILLS.items():
        score = 0
        for skill in expected_skills:
            if skill.lower() in text_lower or skill in skills_detected:
                score += 1
        if score:
            role_scores.append((role, score))

    if role_scores:
        role_scores.sort(key=lambda x: x[1], reverse=True)
        recommended_roles = [role for role, _ in role_scores[:3]]
    else:
        recommended_roles = ["Software Engineer", "Data Analyst", "Frontend Developer"]

    missing = []
    primary_role = recommended_roles[0]
    for skill in ROLE_SKILLS.get(primary_role, ["Python", "SQL", "Git"]):
        if skill.lower() not in text_lower and skill not in skills_detected:
            missing.append(skill)
    if not missing:
        missing = ["Add measurable project impact", "Include role-specific keywords", "Highlight team collaboration examples"]

    strengths = []
    if len(skills_detected) >= 3:
        strengths = [
            f"Shows relevant technical exposure in {', '.join(skills_detected[:3])}.",
            "Includes project-oriented and skill-focused resume content.",
            "Presents a foundation that aligns with technical roles.",
        ]
    else:
        strengths = [
            "Displays a clear foundation in core technical and professional skills.",
            "Shows a plausible profile for entry-level role targeting.",
            "Contains enough keywords to support a role-focused resume strategy.",
        ]

    weaknesses = [
        "Add measurable outcomes to demonstrate impact in previous work or projects.",
        "Expand role-specific keywords to align more closely with the target job description.",
        "Improve clarity around your strongest projects and technical contributions.",
    ]

    suggestions = [
        f"Use resume bullets that connect your skills ({', '.join(skills_detected[:3])}) to actual results and business impact.",
        f"Target your resume toward {primary_role} by adding the missing skills: {', '.join(missing[:3])}.",
        "Add a short project section with technologies used, responsibilities, and measurable outcomes.",
    ]

    feedback = (
        f"Your resume shows a solid foundation in {', '.join(skills_detected[:3])}. "
        f"Focus on adding measurable impact and role-specific improvements for {primary_role}."
    )

    return {
        "resume_score": min(92, max(55, 40 + len(skills_detected) * 8)),
        "ats_score": min(95, max(58, 50 + len(skills_detected) * 7)),
        "skills_detected": skills_detected[:8],
        "missing_skills": missing[:5],
        "strengths": strengths,
        "weaknesses": weaknesses,
        "suggestions": suggestions,
        "recommended_roles": recommended_roles,
        "feedback": feedback,
        "extracted_name": resume_fields.get("name", "Unknown"),
        "extracted_email": resume_fields.get("email", ""),
        "resume_text": resume_text,
    }


def analyze_resume(pdf_path: str, resume_text: str = None):
    try:
        if resume_text is None:
            resume_text = extract_pdf_text(pdf_path)

        resume_fields = extract_resume_fields(resume_text)
        fallback = _fallback_resume_analysis(resume_text, resume_fields)
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key or api_key == "your_groq_api_key_here":
            return fallback

        prompt = f"Student Profile: {resume_fields}\n\nResume text:\n{resume_text}\n\n{RESUME_ANALYSIS_PROMPT}"
        result = run_groq_prompt(prompt)

        if isinstance(result, dict) and "error" in result:
            return fallback

        skills_detected = result.get("skills_detected", resume_fields["skills_detected"])
        missing = result.get("missing_skills", [])
        strengths = result.get("strengths", [])
        weaknesses = result.get("weaknesses", [])
        suggestions = result.get("suggestions", [])
        recommended_roles = result.get("recommended_roles", [])
        feedback = result.get("feedback") or fallback.get("feedback") or "Resume is usable but can be strengthened with more quantified impact and role-specific keywords."

        if not isinstance(skills_detected, list):
            skills_detected = resume_fields["skills_detected"]

        return {
            "resume_score": result.get("resume_score", fallback["resume_score"]),
            "ats_score": result.get("ats_score", fallback["ats_score"]),
            "skills_detected": skills_detected,
            "missing_skills": missing,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "suggestions": suggestions,
            "recommended_roles": recommended_roles,
            "feedback": feedback,
            "extracted_name": resume_fields["name"],
            "extracted_email": resume_fields["email"],
            "resume_text": resume_text,
        }
    except Exception as exc:
        return {"error": f"Resume analysis failed: {str(exc)}"}
