import streamlit as st


DEFAULT_SESSION_KEYS = [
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
]


def reset_session_state():
    for key in DEFAULT_SESSION_KEYS:
        st.session_state.pop(key, None)

    st.session_state.logged_in = False
    st.session_state.user_id = 0
    st.session_state.user_name = "Guest"
    st.session_state.user_email = ""
    st.session_state.is_guest = True
    st.session_state.current_page = "home"
    st.session_state.notification_pref = True
    st.session_state.dark_mode = True
    st.session_state.study_alerts = True
    st.session_state.theme = "system"
    st.session_state.email_notifications = True
    st.session_state.daily_practice_reminder = True
    st.session_state.weekly_progress_report = True
    st.session_state.achievement_notifications = True
    st.session_state.streak_alerts = True
    st.session_state.reminder_time = "19:00"
    st.session_state.practice_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    st.session_state.daily_goal_minutes = 20
    st.session_state.questions_per_day = 5
    st.session_state.preferred_difficulty = "Intermediate"
    st.session_state.preferred_topics = []
    st.session_state.timezone = "UTC"


def set_logged_in_user(user):
    st.session_state.logged_in = True
    st.session_state.user_id = user.id
    st.session_state.user_name = user.full_name
    st.session_state.user_email = user.email
    st.session_state.is_guest = False
    st.session_state.current_page = "dashboard"


def set_guest_mode():
    st.session_state.logged_in = False
    st.session_state.user_id = 0
    st.session_state.user_name = "Guest"
    st.session_state.user_email = ""
    st.session_state.is_guest = True
    st.session_state.current_page = "home"


def set_current_page(page_name: str):
    st.session_state.current_page = page_name
