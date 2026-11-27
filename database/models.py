from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from database.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(200), nullable=False)
    email = Column(String(200), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    college = Column(String(200), nullable=True)
    degree = Column(String(200), nullable=True)
    branch = Column(String(200), nullable=True)
    graduation_year = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    profile = relationship("Profile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    resumes = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
    career_recommendations = relationship("CareerRecommendation", back_populates="user", cascade="all, delete-orphan")
    skill_gaps = relationship("SkillGap", back_populates="user", cascade="all, delete-orphan")
    learning_roadmaps = relationship("LearningRoadmap", back_populates="user", cascade="all, delete-orphan")
    interviews = relationship("Interview", back_populates="user", cascade="all, delete-orphan")
    dsa_progress = relationship("DSAProgress", back_populates="user", cascade="all, delete-orphan")
    jobs = relationship("Job", back_populates="user", cascade="all, delete-orphan")
    chat_history = relationship("ChatHistory", back_populates="user", cascade="all, delete-orphan")
    user_progress = relationship("UserProgress", back_populates="user", uselist=False, cascade="all, delete-orphan")


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    profile_photo = Column(String(500), nullable=True)
    phone_number = Column(String(50), nullable=True)
    location = Column(String(200), nullable=True)
    career_goal = Column(Text, nullable=True)
    skills = Column(Text, nullable=True)
    experience = Column(Text, nullable=True)
    projects = Column(Text, nullable=True)
    preferred_job_role = Column(String(200), nullable=True)
    preferred_location = Column(String(200), nullable=True)
    github_url = Column(String(500), nullable=True)
    linkedin_url = Column(String(500), nullable=True)
    portfolio_url = Column(String(500), nullable=True)
    short_bio = Column(Text, nullable=True)
    theme = Column(String(20), default="system", nullable=False)
    email_notifications = Column(Boolean, default=True, nullable=False)
    daily_practice_reminder = Column(Boolean, default=True, nullable=False)
    weekly_progress_report = Column(Boolean, default=True, nullable=False)
    achievement_notifications = Column(Boolean, default=True, nullable=False)
    streak_alerts = Column(Boolean, default=True, nullable=False)
    reminder_time = Column(String(10), default="19:00", nullable=False)
    practice_days = Column(String(255), default="Monday,Tuesday,Wednesday,Thursday,Friday", nullable=False)
    daily_goal_minutes = Column(Integer, default=20, nullable=False)
    questions_per_day = Column(Integer, default=5, nullable=False)
    preferred_difficulty = Column(String(20), default="Intermediate", nullable=False)
    preferred_topics = Column(Text, default="[]", nullable=True)
    timezone = Column(String(50), default="UTC", nullable=False)
    dark_mode = Column(Boolean, default=True, nullable=False)
    study_alerts = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="profile")


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    file_name = Column(String(255), nullable=True)
    file_path = Column(String(500), nullable=True)
    extracted_text = Column(Text, nullable=True)
    ats_score = Column(Integer, nullable=True)
    skills_detected = Column(Text, nullable=True)
    missing_skills = Column(Text, nullable=True)
    strengths = Column(Text, nullable=True)
    weaknesses = Column(Text, nullable=True)
    suggestions = Column(Text, nullable=True)
    recommended_roles = Column(Text, nullable=True)
    feedback = Column(Text, nullable=True)
    resume_score = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="resumes")


class CareerRecommendation(Base):
    __tablename__ = "career_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_role = Column(String(200), nullable=False)
    match_percentage = Column(Integer, nullable=True)
    explanation = Column(Text, nullable=True)
    next_steps = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="career_recommendations")


class SkillGap(Base):
    __tablename__ = "skill_gaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_role = Column(String(200), nullable=False)
    current_skills = Column(Text, nullable=True)
    missing_skills = Column(Text, nullable=True)
    skill_match_percentage = Column(Integer, nullable=True)
    priority = Column(String(100), nullable=True)
    recommendation = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="skill_gaps")


class LearningRoadmap(Base):
    __tablename__ = "learning_roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_role = Column(String(200), nullable=False)
    study_hours_per_day = Column(String(50), nullable=True)
    duration_days = Column(Integer, nullable=True)
    roadmap_json = Column(Text, nullable=True)
    status = Column(String(50), nullable=True, default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="learning_roadmaps")


class Interview(Base):
    __tablename__ = "interviews"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    mode = Column(String(100), nullable=True)
    difficulty = Column(String(100), nullable=True)
    category = Column(String(100), nullable=True)
    overall_score = Column(Integer, nullable=True)
    technical_score = Column(Integer, nullable=True)
    communication_score = Column(Integer, nullable=True)
    confidence_score = Column(Integer, nullable=True)
    strengths = Column(Text, nullable=True)
    weaknesses = Column(Text, nullable=True)
    recommendations = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="interviews")
    answers = relationship("InterviewAnswer", back_populates="interview", cascade="all, delete-orphan")


class InterviewAnswer(Base):
    __tablename__ = "interview_answers"

    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(Integer, ForeignKey("interviews.id"), nullable=False)
    question = Column(Text, nullable=True)
    answer = Column(Text, nullable=True)
    score = Column(Integer, nullable=True)
    feedback = Column(Text, nullable=True)
    strengths = Column(Text, nullable=True)
    weaknesses = Column(Text, nullable=True)
    improved_answer = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    interview = relationship("Interview", back_populates="answers")


class SavedInterviewQuestion(Base):
    __tablename__ = "saved_interview_questions"
    __table_args__ = (UniqueConstraint("user_id", "question", name="uq_saved_interview_question_user_question"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    role = Column(String(100), nullable=False)
    mode = Column(String(100), nullable=False)
    question = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class DSAQuestion(Base):
    __tablename__ = "dsa_questions"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(100), nullable=False)
    difficulty = Column(String(50), nullable=False)
    title = Column(String(200), nullable=False)
    problem_statement = Column(Text, nullable=False)
    example = Column(Text, nullable=True)
    constraints = Column(Text, nullable=True)
    expected_approach = Column(Text, nullable=True)
    hint = Column(Text, nullable=True)
    explanation = Column(Text, nullable=True)
    solution = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class DSAProgress(Base):
    __tablename__ = "dsa_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("dsa_questions.id"), nullable=True)
    attempted = Column(Boolean, default=False)
    solved = Column(Boolean, default=False)
    score = Column(Integer, nullable=True)
    topic = Column(String(100), nullable=True)
    difficulty = Column(String(50), nullable=True)
    last_attempted_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="dsa_progress")


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_title = Column(String(200), nullable=False)
    company = Column(String(200), nullable=True)
    location = Column(String(200), nullable=True)
    job_type = Column(String(100), nullable=True)
    required_skills = Column(Text, nullable=True)
    experience = Column(String(100), nullable=True)
    salary = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    match_percentage = Column(Integer, nullable=True)
    is_saved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="jobs")


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    prompt = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    context_type = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="chat_history")


class UserProgress(Base):
    __tablename__ = "user_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    profile_score = Column(Integer, nullable=True, default=0)
    resume_score = Column(Integer, nullable=True, default=0)
    skills_score = Column(Integer, nullable=True, default=0)
    dsa_score = Column(Integer, nullable=True, default=0)
    interview_score = Column(Integer, nullable=True, default=0)
    learning_score = Column(Integer, nullable=True, default=0)
    overall_progress = Column(Integer, nullable=True, default=0)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="user_progress")
