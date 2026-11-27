from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from database.models import CareerRecommendation, LearningRoadmap, Profile, Resume, SkillGap, User


def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def create_user(db: Session, full_name: str, email: str, password_hash: str, college: str = None,
                degree: str = None, branch: str = None, graduation_year: int = None):
    user = User(
        full_name=full_name,
        email=email,
        password_hash=password_hash,
        college=college,
        degree=degree,
        branch=branch,
        graduation_year=graduation_year,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_or_create_profile(db: Session, user_id: int):
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if profile is None:
        profile = Profile(user_id=user_id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


def delete_user_account(db: Session, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()
        return True
    return False


def save_career_recommendation(db: Session, user_id: int, target_role: str, match_percentage: int,
                               explanation: str, next_steps: str):
    record = CareerRecommendation(
        user_id=user_id,
        target_role=target_role,
        match_percentage=match_percentage,
        explanation=explanation,
        next_steps=next_steps,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def save_skill_gap(db: Session, user_id: int, target_role: str, current_skills: str,
                   missing_skills: str, skill_match_percentage: int, priority: str, recommendation: str):
    record = SkillGap(
        user_id=user_id,
        target_role=target_role,
        current_skills=current_skills,
        missing_skills=missing_skills,
        skill_match_percentage=skill_match_percentage,
        priority=priority,
        recommendation=recommendation,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def save_learning_roadmap(db: Session, user_id: int, target_role: str, study_hours_per_day: str,
                          duration_days: int, roadmap_json: str):
    record = LearningRoadmap(
        user_id=user_id,
        target_role=target_role,
        study_hours_per_day=study_hours_per_day,
        duration_days=duration_days,
        roadmap_json=roadmap_json,
        status="active",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def save_resume_analysis(db: Session, user_id: int, file_name: str, file_path: str, extracted_text: str,
                        ats_score: int, skills_detected: str, missing_skills: str, strengths: str,
                        weaknesses: str, suggestions: str, recommended_roles: str, resume_score: int,
                        feedback: str = None):
    record = Resume(
        user_id=user_id,
        file_name=file_name,
        file_path=file_path,
        extracted_text=extracted_text,
        ats_score=ats_score,
        skills_detected=skills_detected,
        missing_skills=missing_skills,
        strengths=strengths,
        weaknesses=weaknesses,
        suggestions=suggestions,
        recommended_roles=recommended_roles,
        feedback=feedback,
        resume_score=resume_score,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_resume_analyses(db: Session, user_id: int, search: str = "", days: int = None):
    query = db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.created_at.desc())
    if search:
        search_term = f"%{search.lower()}%"
        query = query.filter(
            (Resume.file_name.ilike(search_term))
            | (Resume.skills_detected.ilike(search_term))
            | (Resume.missing_skills.ilike(search_term))
            | (Resume.suggestions.ilike(search_term))
            | (Resume.recommended_roles.ilike(search_term))
        )
    if days is not None:
        cutoff = datetime.utcnow() - timedelta(days=days)
        query = query.filter(Resume.created_at >= cutoff)
    return query.all()


def get_resume_analysis_by_id(db: Session, resume_id: int, user_id: int):
    return db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == user_id).first()


def delete_resume_analysis(db: Session, resume_id: int, user_id: int):
    record = get_resume_analysis_by_id(db, resume_id, user_id)
    if record is None:
        return False
    db.delete(record)
    db.commit()
    return True
