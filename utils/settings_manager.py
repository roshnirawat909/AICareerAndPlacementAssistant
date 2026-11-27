from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Iterable

import streamlit as st

DEFAULT_THEME = "system"
DEFAULT_REMINDER_TIME = "19:00"
DEFAULT_PRACTICE_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
DEFAULT_TIMEZONE = "UTC"
VALID_DIFFICULTY_LEVELS = ["Beginner", "Intermediate", "Advanced"]
VALID_THEMES = ["light", "dark", "system"]
VALID_TIMEZONES = [
    "UTC",
    "America/New_York",
    "America/Los_Angeles",
    "Europe/London",
    "Europe/Paris",
    "Asia/Kolkata",
    "Asia/Singapore",
    "Australia/Sydney",
]


def normalize_theme(raw_theme: Any) -> str:
    """Normalize theme names used throughout the application.

    Streamlit does not provide reliable browser-system theme detection in this app's server-side setup,
    so the application stores the user's explicit choice and falls back to a dark appearance when the
    theme is set to System Default.
    """
    if raw_theme is None:
        return DEFAULT_THEME

    mapping = {
        "light mode": "light",
        "dark mode": "dark",
        "system default": "system",
        "light": "light",
        "dark": "dark",
        "system": "system",
    }
    value = str(raw_theme).strip().lower()
    return mapping.get(value, DEFAULT_THEME)


def resolve_theme_for_render(theme: Any) -> str:
    normalized = normalize_theme(theme)
    return "dark" if normalized == "system" else normalized


def parse_practice_days(raw_days: Any) -> list[str]:
    if isinstance(raw_days, list):
        return [str(day).strip() for day in raw_days if str(day).strip()]
    if isinstance(raw_days, str):
        text = raw_days.strip()
        if not text:
            return []
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list):
                return [str(day).strip() for day in parsed if str(day).strip()]
        except json.JSONDecodeError:
            pass
        return [part.strip() for part in text.split(",") if part.strip()]
    return []


def serialize_practice_days(days: Iterable[str]) -> str:
    return ",".join(str(day).strip() for day in days if str(day).strip())


def parse_topic_list(raw_topics: Any) -> list[str]:
    if isinstance(raw_topics, list):
        return [str(topic).strip() for topic in raw_topics if str(topic).strip()]
    if isinstance(raw_topics, str):
        text = raw_topics.strip()
        if not text:
            return []
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list):
                return [str(topic).strip() for topic in parsed if str(topic).strip()]
        except json.JSONDecodeError:
            pass
        return [part.strip() for part in text.split(",") if part.strip()]
    return []


def validate_reminder_time(value: Any) -> str:
    if value in (None, ""):
        return DEFAULT_REMINDER_TIME
    text = str(value).strip()
    try:
        datetime.strptime(text, "%H:%M")
        return text
    except ValueError as exc:  # pragma: no cover - defensive validation only
        raise ValueError("Reminder time must be in HH:MM format.") from exc


def validate_settings(settings: dict[str, Any]) -> dict[str, Any]:
    theme = normalize_theme(settings.get("theme", DEFAULT_THEME))
    if theme not in VALID_THEMES:
        raise ValueError("Invalid theme selection.")

    if not isinstance(settings.get("daily_goal_minutes", 20), (int, float)):
        raise ValueError("Daily practice duration must be a number.")
    daily_goal_minutes = int(settings["daily_goal_minutes"])
    if daily_goal_minutes < 5 or daily_goal_minutes > 300:
        raise ValueError("Daily practice duration must be between 5 and 300 minutes.")

    questions_per_day = int(settings.get("questions_per_day", 5))
    if questions_per_day < 1 or questions_per_day > 50:
        raise ValueError("Questions per day must be between 1 and 50.")

    difficulty = str(settings.get("preferred_difficulty", "Intermediate")).strip()
    if difficulty not in VALID_DIFFICULTY_LEVELS:
        raise ValueError("Preferred difficulty must be Beginner, Intermediate, or Advanced.")

    timezone_name = str(settings.get("timezone", DEFAULT_TIMEZONE)).strip() or DEFAULT_TIMEZONE
    if timezone_name not in VALID_TIMEZONES:
        raise ValueError("Invalid time zone selection.")

    reminder_time = validate_reminder_time(settings.get("reminder_time", DEFAULT_REMINDER_TIME))
    practice_days = parse_practice_days(settings.get("practice_days", DEFAULT_PRACTICE_DAYS))
    if not practice_days:
        raise ValueError("At least one practice day must be selected.")

    return {
        "theme": theme,
        "email_notifications": bool(settings.get("email_notifications", True)),
        "daily_practice_reminder": bool(settings.get("daily_practice_reminder", True)),
        "weekly_progress_report": bool(settings.get("weekly_progress_report", True)),
        "achievement_notifications": bool(settings.get("achievement_notifications", True)),
        "streak_alerts": bool(settings.get("streak_alerts", True)),
        "reminder_time": reminder_time,
        "practice_days": practice_days,
        "daily_goal_minutes": daily_goal_minutes,
        "questions_per_day": questions_per_day,
        "preferred_difficulty": difficulty,
        "preferred_topics": parse_topic_list(settings.get("preferred_topics", [])),
        "timezone": timezone_name,
    }


def get_default_settings() -> dict[str, Any]:
    return {
        "theme": DEFAULT_THEME,
        "email_notifications": True,
        "daily_practice_reminder": True,
        "weekly_progress_report": True,
        "achievement_notifications": True,
        "streak_alerts": True,
        "reminder_time": DEFAULT_REMINDER_TIME,
        "practice_days": list(DEFAULT_PRACTICE_DAYS),
        "daily_goal_minutes": 20,
        "questions_per_day": 5,
        "preferred_difficulty": "Intermediate",
        "preferred_topics": [],
        "timezone": DEFAULT_TIMEZONE,
    }


def merge_session_settings(base_settings: dict[str, Any], session_state: dict[str, Any] | None = None) -> dict[str, Any]:
    merged = dict(base_settings)
    source = session_state or {}

    session_keys = [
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

    for key in session_keys:
        if key not in source or source.get(key) is None:
            continue
        merged[key] = source[key]

    if "theme" in source and source.get("theme") is not None:
        merged["theme"] = normalize_theme(source["theme"])

    return validate_settings(merged)


def get_profile_settings(profile: Any) -> dict[str, Any]:
    defaults = get_default_settings()
    if profile is None:
        return defaults

    settings = defaults.copy()
    settings["theme"] = normalize_theme(getattr(profile, "theme", None) or defaults["theme"])
    settings["email_notifications"] = bool(getattr(profile, "email_notifications", None) if getattr(profile, "email_notifications", None) is not None else True)
    settings["daily_practice_reminder"] = bool(getattr(profile, "daily_practice_reminder", None) if getattr(profile, "daily_practice_reminder", None) is not None else True)
    settings["weekly_progress_report"] = bool(getattr(profile, "weekly_progress_report", None) if getattr(profile, "weekly_progress_report", None) is not None else True)
    settings["achievement_notifications"] = bool(getattr(profile, "achievement_notifications", None) if getattr(profile, "achievement_notifications", None) is not None else True)
    settings["streak_alerts"] = bool(getattr(profile, "streak_alerts", None) if getattr(profile, "streak_alerts", None) is not None else True)
    settings["reminder_time"] = validate_reminder_time(getattr(profile, "reminder_time", None) or defaults["reminder_time"])
    settings["practice_days"] = parse_practice_days(getattr(profile, "practice_days", None) or defaults["practice_days"])
    settings["daily_goal_minutes"] = int(getattr(profile, "daily_goal_minutes", None) or defaults["daily_goal_minutes"])
    settings["questions_per_day"] = int(getattr(profile, "questions_per_day", None) or defaults["questions_per_day"])
    settings["preferred_difficulty"] = str(getattr(profile, "preferred_difficulty", None) or defaults["preferred_difficulty"]).strip()
    settings["preferred_topics"] = parse_topic_list(getattr(profile, "preferred_topics", None) or [])
    settings["timezone"] = str(getattr(profile, "timezone", None) or defaults["timezone"]).strip() or defaults["timezone"]
    return validate_settings(settings)


def apply_settings_to_session(settings: dict[str, Any]) -> dict[str, Any]:
    valid = validate_settings(settings)
    for key, value in valid.items():
        st.session_state[key] = value
    st.session_state["theme"] = valid["theme"]
    st.session_state["dark_mode"] = resolve_theme_for_render(valid["theme"]) == "dark"
    return valid


def reset_settings_to_defaults() -> dict[str, Any]:
    defaults = get_default_settings()
    st.session_state.update(defaults)
    st.session_state["theme"] = defaults["theme"]
    st.session_state["dark_mode"] = resolve_theme_for_render(defaults["theme"]) == "dark"
    return defaults
