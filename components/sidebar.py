import base64
from io import BytesIO
from pathlib import Path

import streamlit as st
from PIL import Image

from auth.session import set_current_page
from database.database import SessionLocal
from database.models import Profile
from utils.settings_manager import resolve_theme_for_render


DEFAULT_AVATAR = (
    "data:image/svg+xml;base64,"
    + base64.b64encode(
        b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96">'
        b'<rect width="96" height="96" rx="48" fill="#334155"/>'
        b'<circle cx="48" cy="35" r="17" fill="#cbd5e1"/>'
        b'<path d="M17 91c2-20 14-31 31-31s29 11 31 31" fill="#cbd5e1"/>'
        b"</svg>"
    ).decode("ascii")
)

def _get_profile_avatar(user_id: int):
    if user_id <= 0:
        return DEFAULT_AVATAR

    db = SessionLocal()
    try:
        profile_photo = (
            db.query(Profile.profile_photo)
            .filter(Profile.user_id == user_id)
            .scalar()
        )
    finally:
        db.close()

    if not profile_photo:
        return DEFAULT_AVATAR

    photo_path = Path(profile_photo)
    if not photo_path.is_file():
        return DEFAULT_AVATAR

    with Image.open(photo_path) as image:
        avatar = image.convert("RGB")
        avatar.thumbnail((96, 96))
        image_buffer = BytesIO()
        avatar.save(image_buffer, format="JPEG", quality=82, optimize=True)

    encoded_image = base64.b64encode(image_buffer.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded_image}"


def render_sidebar():
    logged_in = st.session_state.get("logged_in", False)
    avatar = _get_profile_avatar(st.session_state.get("user_id") or 0) if logged_in else DEFAULT_AVATAR
    is_profile_page = logged_in and st.session_state.get("current_page") == "profile"
    border_color = "#60a5fa" if is_profile_page else "rgba(148, 163, 184, 0.55)"
    theme = resolve_theme_for_render(st.session_state.get("theme", "system"))
    footer_background = "rgba(15, 23, 42, 0.98)" if theme == "dark" else "rgba(255, 255, 255, 0.98)"
    footer_border = "rgba(148, 163, 184, 0.2)" if theme == "dark" else "rgba(148, 163, 184, 0.35)"

    st.markdown(
        f"""
        <style>
        .stApp [data-testid="stSidebar"][aria-expanded="true"] [data-testid="stSidebarNav"] {{
            padding-bottom: 5rem;
        }}
        .stApp [data-testid="stSidebar"][aria-expanded="true"] [data-testid="stSidebarContent"] {{
            transform: translateZ(0) !important;
        }}
        .stApp [data-testid="stSidebar"][aria-expanded="true"] [data-testid="stSidebarUserContent"] {{
            position: fixed !important;
            left: 0 !important;
            bottom: 0 !important;
            width: 100% !important;
            height: 5rem !important;
            padding: 0 !important;
            z-index: 998 !important;
            background: {footer_background} !important;
            border-top: 1px solid {footer_border};
        }}
        .stApp [data-testid="stSidebar"] .st-key-sidebar_profile button {{
            position: fixed !important;
            left: 1.25rem !important;
            bottom: 1rem !important;
            z-index: 999 !important;
            width: 3.5rem !important;
            min-width: 3.5rem !important;
            height: 3.5rem !important;
            min-height: 3.5rem !important;
            padding: 0 !important;
            border: 3px solid {border_color} !important;
            border-radius: 50% !important;
            background-color: #334155 !important;
            background-image: url("{avatar}") !important;
            background-position: center !important;
            background-repeat: no-repeat !important;
            background-size: cover !important;
            color: transparent !important;
            font-size: 0 !important;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.2);
            transition: transform 160ms ease, box-shadow 160ms ease;
        }}
        .stApp [data-testid="stSidebar"] .st-key-sidebar_profile button p {{
            margin: 0 !important;
            color: transparent !important;
            font-size: 0 !important;
            line-height: 0 !important;
        }}
        .stApp [data-testid="stSidebar"] .st-key-sidebar_profile button:hover {{
            transform: scale(1.06);
            box-shadow: 0 4px 14px rgba(37, 99, 235, 0.35);
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.sidebar:
        st.button(
            "My Profile",
            key="sidebar_profile",
            help="My Profile",
            on_click=set_current_page,
            args=("profile" if logged_in else "login",),
        )
