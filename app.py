import streamlit as st

from auth.session import set_guest_mode
from components.sidebar import render_sidebar
from database.database import init_db
from pages.career_recommendation import render_career_recommendation_page
from pages.dashboard import render_dashboard
from pages.ai_assistant import render_ai_assistant_page
from pages.dsa_practice import render_dsa_page
from pages.home import render_home_page
from pages.interview import render_interview_page
from pages.jobs import render_jobs_page
from pages.login import render_login_page
from pages.profile import render_profile_page
from pages.register import render_register_page
from pages.resume_analyzer import render_resume_analyzer
from pages.roadmap import render_roadmap_page
from pages.saved_analyses import render_saved_analyses_page
from pages.saved_interviews import render_saved_interviews_page
from pages.settings import render_settings_page
from pages.skill_gap import render_skill_gap_page

st.set_page_config(
    page_title="AI Career & Placement Assistant",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)


def initialize_app():
    """Initialize essential app state and database."""
    init_db()

    defaults = {
        "logged_in": False,
        "user_id": 0,
        "user_name": "Guest",
        "user_email": "",
        "is_guest": True,
        "current_page": "home",
        "theme": "system",
        "dark_mode": True,
        "notification_pref": True,
        "study_alerts": True,
        "email_notifications": True,
        "daily_practice_reminder": True,
        "weekly_progress_report": True,
        "achievement_notifications": True,
        "streak_alerts": True,
        "reminder_time": "19:00",
        "practice_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
        "daily_goal_minutes": 20,
        "questions_per_day": 5,
        "preferred_difficulty": "Intermediate",
        "preferred_topics": [],
        "timezone": "UTC",
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    if (
        st.session_state.get("logged_in") is False
        and st.session_state.get("current_page") in {"dashboard", "profile"}
    ):
        set_guest_mode()


def main():
    initialize_app()

    flash_message = st.session_state.pop("flash_toast", None)
    if flash_message:
        st.toast(flash_message, icon="👋")

    render_sidebar()

    page = st.session_state.get("current_page", "home")

    if st.session_state.get("logged_in", False) and page == "dashboard":
        render_dashboard()
    elif st.session_state.get("logged_in", False) and page == "profile":
        render_profile_page()
    elif page == "career":
        render_career_recommendation_page()
    elif page == "skill_gap":
        render_skill_gap_page()
    elif page == "roadmap":
        render_roadmap_page()
    elif page == "interview":
        render_interview_page()
    elif page == "saved_analyses":
        render_saved_analyses_page()
    elif page == "saved_interviews":
        render_saved_interviews_page()
    elif page == "dsa":
        render_dsa_page()
    elif page == "jobs":
        render_jobs_page()
    elif page == "ai_assistant":
        render_ai_assistant_page()
    elif page == "settings":
        render_settings_page()
    elif page == "resume_analyzer":
        render_resume_analyzer()
    elif page == "login":
        render_login_page()
    elif page == "register":
        render_register_page()
    else:
        render_home_page()


if __name__ == "__main__":
    main()
