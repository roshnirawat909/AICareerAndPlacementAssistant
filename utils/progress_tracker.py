def calculate_user_progress(profile_score=0, resume_score=0, skills_score=0, dsa_score=0, interview_score=0, learning_score=0):
    breakdown = {
        "profile_score": profile_score,
        "resume_score": resume_score,
        "skills_score": skills_score,
        "dsa_score": dsa_score,
        "interview_score": interview_score,
        "learning_score": learning_score,
    }

    overall_progress = round(
        sum(breakdown.values()) / len(breakdown)
    )

    return {
        "overall_progress": max(0, min(100, overall_progress)),
        "breakdown": breakdown,
    }
