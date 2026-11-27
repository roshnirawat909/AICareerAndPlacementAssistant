import json
from datetime import datetime

import streamlit as st

from auth.authentication import change_password, logout_user
from components.navbar import render_navbar
from database.database import SessionLocal
from database.models import Profile, User
from utils.settings_manager import (
    DEFAULT_PRACTICE_DAYS,
    VALID_DIFFICULTY_LEVELS,
    VALID_TIMEZONES,
    apply_settings_to_session,
    get_default_settings,
    get_profile_settings,
    merge_session_settings,
    normalize_theme,
    parse_practice_days,
    resolve_theme_for_render,
    serialize_practice_days,
    validate_settings,
)

TOPIC_OPTIONS = [
    "Python",
    "SQL",
    "Data Structures",
    "Algorithms",
    "Machine Learning",
    "Data Analysis",
    "Web Development",
    "System Design",
    "Cloud",
    "DSA",
]


def get_theme_index(theme_value: str) -> int:
    normalized = normalize_theme(theme_value)
    labels = ["Light Mode", "Dark Mode", "System Default"]
    values = ["light", "dark", "system"]
    return values.index(normalized) if normalized in values else labels.index("System Default")


def render_settings_page():
    if "confirm_reset" not in st.session_state:
        st.session_state["confirm_reset"] = False

    render_navbar()
    st.title("Settings")
    st.caption("Customize how the app looks, how it notifies you, and how you practice.")

    db = SessionLocal() if st.session_state.get("logged_in", False) else None
    profile = None
    user = None

    if db is not None:
        user = db.query(User).filter(User.id == st.session_state.user_id).first()
        if user is None:
            st.warning("User session is invalid. Please log in again.")
            db.close()
            return
        profile = db.query(Profile).filter(Profile.user_id == st.session_state.user_id).first()
        if profile is None:
            profile = Profile(user_id=st.session_state.user_id)
            db.add(profile)
            db.commit()
            db.refresh(profile)

    current_settings = get_profile_settings(profile) if profile is not None else merge_session_settings(get_default_settings(), st.session_state)
    current_theme_label = ["Light Mode", "Dark Mode", "System Default"][get_theme_index(current_settings["theme"])]

    with st.form("settings_form"):
        st.subheader("Notifications")
        st.caption("These preferences control app preference state only. A working email or scheduler service is still required for actual delivery.")
        email_notifications = st.checkbox("Email notifications", value=current_settings["email_notifications"])
        weekly_progress_report = st.checkbox("Weekly progress reports", value=current_settings["weekly_progress_report"])
        achievement_notifications = st.checkbox("Achievement notifications", value=current_settings["achievement_notifications"])
        streak_alerts = st.checkbox("Practice streak alerts", value=current_settings["streak_alerts"])

        st.subheader("Learning Preferences")
        questions_per_day = st.number_input(
            "Target questions per day",
            min_value=1,
            max_value=50,
            value=int(current_settings["questions_per_day"]),
            step=1,
        )
        preferred_difficulty = st.selectbox(
            "Preferred difficulty",
            options=VALID_DIFFICULTY_LEVELS,
            index=VALID_DIFFICULTY_LEVELS.index(current_settings["preferred_difficulty"])
            if current_settings["preferred_difficulty"] in VALID_DIFFICULTY_LEVELS else 1,
        )
        preferred_topics = st.multiselect(
            "Preferred learning topics",
            options=TOPIC_OPTIONS,
            default=current_settings["preferred_topics"],
        )

        st.subheader("Practice Schedule")
        daily_practice_reminder = st.checkbox("Enable daily reminders", value=current_settings["daily_practice_reminder"])
        reminder_time = st.time_input("Preferred reminder time", value=datetime.strptime(current_settings["reminder_time"], "%H:%M").time())
        practice_days = st.multiselect(
            "Practice days",
            options=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            default=parse_practice_days(current_settings["practice_days"]) or DEFAULT_PRACTICE_DAYS,
        )
        daily_goal_minutes = st.number_input(
            "Daily practice duration (minutes)",
            min_value=5,
            max_value=300,
            value=int(current_settings["daily_goal_minutes"]),
            step=5,
        )
        timezone = st.selectbox("Preferred time zone", options=VALID_TIMEZONES, index=VALID_TIMEZONES.index(current_settings["timezone"]) if current_settings["timezone"] in VALID_TIMEZONES else 0)

        st.subheader("Account & Privacy")
        if st.session_state.get("logged_in", False):
            st.info(f"Signed in as: {user.full_name} ({user.email})")
        else:
            st.info("Guest mode is active. Preferences are kept in the current session only.")

        submitted = st.form_submit_button("Save All Settings")

    if submitted:
        try:
            resolved_theme = st.session_state.get("theme", current_settings.get("theme", "system"))
            settings = validate_settings(
                {
                    "theme": resolved_theme,
                    "email_notifications": email_notifications,
                    "daily_practice_reminder": daily_practice_reminder,
                    "weekly_progress_report": weekly_progress_report,
                    "achievement_notifications": achievement_notifications,
                    "streak_alerts": streak_alerts,
                    "reminder_time": reminder_time.strftime("%H:%M"),
                    "practice_days": practice_days,
                    "daily_goal_minutes": daily_goal_minutes,
                    "questions_per_day": questions_per_day,
                    "preferred_difficulty": preferred_difficulty,
                    "preferred_topics": preferred_topics,
                    "timezone": timezone,
                }
            )
            if profile is not None:
                profile.theme = settings["theme"]
                profile.email_notifications = settings["email_notifications"]
                profile.daily_practice_reminder = settings["daily_practice_reminder"]
                profile.weekly_progress_report = settings["weekly_progress_report"]
                profile.achievement_notifications = settings["achievement_notifications"]
                profile.streak_alerts = settings["streak_alerts"]
                profile.reminder_time = settings["reminder_time"]
                profile.practice_days = serialize_practice_days(settings["practice_days"])
                profile.daily_goal_minutes = settings["daily_goal_minutes"]
                profile.questions_per_day = settings["questions_per_day"]
                profile.preferred_difficulty = settings["preferred_difficulty"]
                profile.preferred_topics = json.dumps(settings["preferred_topics"])
                profile.timezone = settings["timezone"]
                profile.dark_mode = resolve_theme_for_render(settings["theme"]) == "dark"
                profile.study_alerts = settings["daily_practice_reminder"]
                db.commit()
            else:
                apply_settings_to_session(settings)
            st.session_state["theme"] = settings["theme"]
            st.session_state["dark_mode"] = resolve_theme_for_render(settings["theme"]) == "dark"
            st.success("Settings saved successfully.")
        except ValueError as exc:
            st.error(str(exc))

    st.markdown("---")
    if st.session_state.get("logged_in", False):
        with st.form("password_change_form"):
            st.subheader("Change Password")
            current_password = st.text_input("Current password", type="password")
            new_password = st.text_input("New password", type="password")
            confirm_new_password = st.text_input("Confirm new password", type="password")
            password_submitted = st.form_submit_button("Update Password")

        if password_submitted:
            success, message = change_password(db, st.session_state.user_id, current_password, new_password, confirm_new_password)
            if success:
                st.success(message)
            else:
                st.error(message)

        export_data = {
            "user": {
                "name": user.full_name,
                "email": user.email,
                "college": user.college,
                "degree": user.degree,
                "branch": user.branch,
                "graduation_year": user.graduation_year,
            },
            "profile": {
                "career_goal": profile.career_goal,
                "location": profile.location,
                "preferred_job_role": profile.preferred_job_role,
                "skills": profile.skills,
            },
            "settings": get_profile_settings(profile),
        }
        export_json = json.dumps(export_data, indent=2, default=str)
        st.download_button(
            label="Export My Data",
            data=export_json,
            file_name=f"{user.email}_data_export.json",
            mime="application/json",
        )

        confirm_delete = st.checkbox("I understand this will permanently delete my account and all associated personal data.", key="delete_confirm")
        if st.button("Delete Account") and confirm_delete:
            try:
                db.delete(profile)
                db.delete(user)
                db.commit()
                st.session_state.clear()
                st.success("Account deleted successfully.")
                st.rerun()
            except Exception as exc:  # pragma: no cover - runtime safety guard
                db.rollback()
                st.error(f"Unable to delete account: {exc}")

        if st.button("Log Out"):
            logout_user()
    else:
        st.info("Account and privacy controls are available for logged-in users only.")

    if st.button("Reset to Defaults"):
        st.session_state["confirm_reset"] = True

    if st.session_state.get("confirm_reset", False):
        st.warning("This resets only your preference settings. It does not delete your account, history, or achievements.")
        if st.button("Confirm Reset Settings"):
            defaults = get_default_settings()
            try:
                validated = validate_settings(defaults)
                if profile is not None:
                    profile.theme = validated["theme"]
                    profile.email_notifications = validated["email_notifications"]
                    profile.daily_practice_reminder = validated["daily_practice_reminder"]
                    profile.weekly_progress_report = validated["weekly_progress_report"]
                    profile.achievement_notifications = validated["achievement_notifications"]
                    profile.streak_alerts = validated["streak_alerts"]
                    profile.reminder_time = validated["reminder_time"]
                    profile.practice_days = serialize_practice_days(validated["practice_days"])
                    profile.daily_goal_minutes = validated["daily_goal_minutes"]
                    profile.questions_per_day = validated["questions_per_day"]
                    profile.preferred_difficulty = validated["preferred_difficulty"]
                    profile.preferred_topics = json.dumps(validated["preferred_topics"])
                    profile.timezone = validated["timezone"]
                    profile.dark_mode = resolve_theme_for_render(validated["theme"]) == "dark"
                    profile.study_alerts = validated["daily_practice_reminder"]
                    db.commit()
                else:
                    apply_settings_to_session(validated)
                st.session_state["theme"] = validated["theme"]
                st.session_state["dark_mode"] = resolve_theme_for_render(validated["theme"]) == "dark"
                st.session_state["confirm_reset"] = False
                st.success("Settings reset to defaults.")
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))

    if db is not None:
        db.close()


if __name__ == "__main__":
    render_settings_page()
