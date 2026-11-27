import re

import streamlit as st
from sqlalchemy.orm import Session

from auth.password import hash_password, verify_password
from auth.session import set_logged_in_user, set_guest_mode
from database.crud import create_user, get_user_by_email
from database.models import User


def is_valid_email(email: str) -> bool:
    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    return bool(re.match(pattern, email.strip()))


def register_user(db: Session, form_data: dict):
    full_name = (form_data.get("full_name") or "").strip()
    email = (form_data.get("email") or "").strip()
    password = form_data.get("password") or ""
    confirm_password = form_data.get("confirm_password") or ""
    college = (form_data.get("college") or "").strip()
    degree = (form_data.get("degree") or "").strip()
    branch = (form_data.get("branch") or "").strip()
    graduation_year = form_data.get("graduation_year")

    if not all([full_name, email, password, confirm_password, college, degree, branch]):
        return False, "Please fill in all required fields."

    if not is_valid_email(email):
        return False, "Please enter a valid email address."

    if len(password) < 8:
        return False, "Password must be at least 8 characters long."

    if password != confirm_password:
        return False, "Passwords do not match."

    existing_user = get_user_by_email(db, email.lower())
    if existing_user:
        return False, "This email is already registered. Please login instead."

    try:
        hashed_password = hash_password(password)
        user = create_user(
            db,
            full_name=full_name,
            email=email.lower(),
            password_hash=hashed_password,
            college=college,
            degree=degree,
            branch=branch,
            graduation_year=int(graduation_year) if graduation_year not in (None, "") else None,
        )
        return True, user
    except Exception as exc:
        return False, f"Registration failed: {str(exc)}"


def login_user(db: Session, email: str, password: str):
    email = (email or "").strip().lower()
    password = password or ""

    if not email or not password:
        return False, "Email and password are required."

    if not is_valid_email(email):
        return False, "Please enter a valid email address."

    user = get_user_by_email(db, email)
    if not user:
        return False, "No account found with this email."

    if not verify_password(password, user.password_hash):
        return False, "Incorrect password. Please try again."

    set_logged_in_user(user)
    return True, user


def logout_user():
    for key in [
        "logged_in",
        "user_id",
        "user_name",
        "user_email",
        "is_guest",
        "current_page",
        "notification_pref",
        "dark_mode",
        "study_alerts",
        "theme",
        "email_notifications",
        "daily_practice_reminder",
        "weekly_progress_report",
        "achievement_notifications",
        "streak_alerts",
        "reminder_time",
        "practice_days",
        "daily_goal_minutes",
        "questions_per_day",
        "preferred_difficulty",
        "preferred_topics",
        "timezone",
    ]:
        st.session_state.pop(key, None)

    set_guest_mode()
    st.success("Logged out successfully.")
    st.session_state.current_page = "home"
    st.rerun()


def change_password(db: Session, user_id: int, current_password: str, new_password: str, confirm_new_password: str):
    if not current_password or not new_password or not confirm_new_password:
        return False, "Current password and new password are required."

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        return False, "User not found."

    if not verify_password(current_password, user.password_hash):
        return False, "Current password is incorrect."

    if len(new_password) < 8:
        return False, "New password must be at least 8 characters long."

    if new_password != confirm_new_password:
        return False, "New password and confirmation do not match."

    user.password_hash = hash_password(new_password)
    db.commit()
    return True, "Password updated successfully."
