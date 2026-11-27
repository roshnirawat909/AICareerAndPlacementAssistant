import random
from typing import Dict, List


def generate_interview_result(role: str, mode: str, question: str, answer: str):
    normalized_answer = (answer or "").strip()
    keywords = {
        "Software Engineer": ["data structures", "algorithm", "complexity", "scalability", "design", "testing"],
        "Data Analyst": ["sql", "dashboard", "analysis", "insights", "reporting", "metrics"],
        "Data Scientist": ["model", "statistics", "evaluation", "feature", "accuracy", "experiment"],
        "Backend Developer": ["api", "database", "server", "scalability", "security", "testing"],
        "Frontend Developer": ["ui", "responsive", "accessibility", "javascript", "component", "performance"],
        "Full Stack Developer": ["frontend", "backend", "database", "api", "deployment", "full stack"],
        "AI/ML Engineer": ["model", "training", "feature", "data", "evaluation", "deployment"],
    }

    role_keywords = keywords.get(role, ["technical", "problem solving", "communication"])
    found_keywords = [kw for kw in role_keywords if kw.lower() in normalized_answer.lower()]

    score = 65
    if found_keywords:
        score += min(25, len(found_keywords) * 6)
    if len(normalized_answer.split()) > 15:
        score += 5
    if "not sure" in normalized_answer.lower() or "i think" in normalized_answer.lower():
        score -= 10

    score = max(40, min(100, score))

    strengths = [
        "Clear understanding of the core concept.",
        "Good practical explanation.",
        "Answer shows relevant domain knowledge.",
    ]
    weaknesses = [
        "Could include more concrete examples.",
        "Add deeper explanation of trade-offs.",
        "Strengthen your reasoning with measurable outcomes.",
    ]

    if found_keywords:
        strengths.insert(0, f"Mentioned relevant keywords for {role}: {', '.join(found_keywords[:3])}.")

    if score >= 80:
        feedback = "Strong answer. You explained the concept clearly and connected it to real-world use cases."
    elif score >= 65:
        feedback = "Good answer. You have the right idea but could improve the depth and structure of your explanation."
    else:
        feedback = "Your answer is directionally correct. Add more concrete examples and stronger reasoning to improve confidence."

    improved_answer = (
        f"For {role}, a stronger answer would explain the concept, give an example, and discuss trade-offs. "
        f"For instance, '{question}' can be answered by highlighting the main idea, its benefits, and when to prefer one approach over another."
    )

    return {
        "role": role,
        "mode": mode,
        "question": question,
        "answer": answer,
        "score": score,
        "feedback": feedback,
        "strengths": strengths[:3],
        "weaknesses": weaknesses[:3],
        "improved_answer": improved_answer,
    }
