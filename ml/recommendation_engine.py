import re
from typing import Dict, List

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROLE_LIBRARY = {
    "Data Analyst": {
        "skills": ["sql", "excel", "python", "pandas", "statistics", "data visualization", "reporting"],
        "keywords": ["sql", "excel", "python", "dashboard", "analytics", "statistics", "reporting"],
    },
    "Data Scientist": {
        "skills": ["python", "statistics", "machine learning", "sql", "pandas", "numpy", "model evaluation", "experiments"],
        "keywords": ["python", "statistics", "machine learning", "data science", "ml", "model", "sql"],
    },
    "Frontend Developer": {
        "skills": ["html", "css", "javascript", "react", "ui design", "responsive design", "accessibility"],
        "keywords": ["html", "css", "javascript", "react", "frontend", "design", "ui"],
    },
    "Backend Developer": {
        "skills": ["python", "sql", "api", "django", "flask", "database", "testing", "system design"],
        "keywords": ["python", "api", "sql", "backend", "database", "django", "flask"],
    },
    "Full Stack Developer": {
        "skills": ["python", "javascript", "react", "sql", "api", "html", "css", "deployment"],
        "keywords": ["python", "javascript", "react", "sql", "api", "full stack", "frontend", "backend"],
    },
    "AI/ML Engineer": {
        "skills": ["python", "machine learning", "deep learning", "numpy", "pandas", "tensorflow", "pytorch", "model deployment"],
        "keywords": ["python", "machine learning", "deep learning", "ai", "pytorch", "tensorflow", "models"],
    },
    "Software Engineer": {
        "skills": ["python", "java", "data structures", "algorithms", "system design", "testing", "oop"],
        "keywords": ["python", "java", "algorithms", "oop", "system design", "software engineering"],
    },
    "Product Analyst": {
        "skills": ["sql", "excel", "analytics", "product metrics", "communication", "prioritization", "research"],
        "keywords": ["sql", "analytics", "metrics", "product", "research", "decision making"],
    },
}


def _normalize_skill_text(skills: List[str]) -> List[str]:
    cleaned = []
    for skill in skills or []:
        if not skill:
            continue
        text = re.sub(r"[^a-zA-Z0-9\s+-]", "", str(skill)).strip().lower()
        if text:
            cleaned.append(text)
    return cleaned


def _role_profile_text(role_name: str, role_data: Dict[str, List[str]]) -> str:
    skills = " ".join(role_data.get("skills", []) + role_data.get("keywords", []))
    return f"{role_name} {skills}"


def recommend_roles_for_profile(profile_skills: List[str], limit: int = 5):
    normalized_user_skills = _normalize_skill_text(profile_skills)
    user_text = " ".join(normalized_user_skills) if normalized_user_skills else "student learner"

    role_names = list(ROLE_LIBRARY.keys())
    role_texts = [_role_profile_text(role, ROLE_LIBRARY[role]) for role in role_names]

    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform([user_text] + role_texts)
    similarities = cosine_similarity(vectors[0:1], vectors[1:])[0]

    ranked = []
    for role_name, score in sorted(zip(role_names, similarities), key=lambda item: item[1], reverse=True):
        match_percentage = round(float(score) * 100)
        if match_percentage < 5:
            continue
        explanation = (
            f"Your profile aligns well with {role_name} because it matches your strongest skills in "
            f"{', '.join(sorted(set(normalized_user_skills) & set(ROLE_LIBRARY[role_name]['skills'] + ROLE_LIBRARY[role_name]['keywords']))[:3] or ['core technical fundamentals'])}."
        )
        ranked.append({
            "target_role": role_name,
            "match_percentage": match_percentage,
            "explanation": explanation,
            "next_steps": f"Strengthen your fundamentals in {', '.join(ROLE_LIBRARY[role_name]['skills'][:3])} and build a project demonstrating them.",
        })

    if not ranked:
        ranked = [{
            "target_role": "Software Engineer",
            "match_percentage": 55,
            "explanation": "Your profile has a good foundation, and a structured upskilling plan can help you improve alignment with software roles.",
            "next_steps": "Focus on data structures, algorithms, and one end-to-end project relevant to your target role.",
        }]

    return ranked[:limit]


def analyze_skill_gap(current_skills: List[str], target_role: str):
    normalized_current = set(_normalize_skill_text(current_skills))
    role_data = ROLE_LIBRARY.get(target_role, ROLE_LIBRARY["Software Engineer"])
    required_skills = set(_normalize_skill_text(role_data["skills"]))
    missing = sorted(required_skills - normalized_current)
    overlap = sorted(required_skills & normalized_current)

    if required_skills:
        match_percentage = round((len(overlap) / len(required_skills)) * 100)
    else:
        match_percentage = 0

    return {
        "target_role": target_role,
        "current_skills": sorted(normalized_current),
        "missing_skills": missing[:8],
        "skill_match_percentage": match_percentage,
        "priority": "High" if missing else "Low",
        "recommendation": (
            f"Focus on the following skills to increase your match for {target_role}: "
            + ", ".join(missing[:5]) if missing else "You already meet most of the role requirements."
        ),
    }


def build_learning_roadmap(target_role: str, study_hours_per_day: int = 2, duration_days: int = 30):
    role_data = ROLE_LIBRARY.get(target_role, ROLE_LIBRARY["Software Engineer"])
    skills = role_data["skills"][:6]
    roadmap = []
    for idx, skill in enumerate(skills, start=1):
        roadmap.append({
            "week": idx,
            "topic": skill.title(),
            "subtopics": [f"Concepts for {skill.title()}", f"Practical exercises for {skill.title()}", f"Mini-project around {skill.title()}"],
            "difficulty": "Beginner" if idx <= 2 else "Intermediate",
            "estimated_hours": max(4, study_hours_per_day * 4),
            "practice_task": f"Build a small exercise or task focused on {skill.title()}.",
            "mini_project": f"Create a mini app/project using {skill.title()}.",
        })

    return {
        "target_role": target_role,
        "study_hours_per_day": study_hours_per_day,
        "duration_days": duration_days,
        "roadmap": roadmap,
    }
