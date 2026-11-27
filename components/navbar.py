
import streamlit as st


def apply_global_theme():
    from utils.settings_manager import resolve_theme_for_render

    theme = resolve_theme_for_render(st.session_state.get("theme", "system"))
    is_dark = theme == "dark"
    theme_bg = "#0b1120" if is_dark else "#f8fafc"
    theme_fg = "#e2e8f0" if is_dark else "#0f172a"
    theme_panel = "rgba(15, 23, 42, 0.88)" if is_dark else "rgba(255, 255, 255, 0.9)"
    theme_border = "rgba(148, 163, 184, 0.2)" if is_dark else "rgba(148, 163, 184, 0.35)"
    theme_button = "#0b1120" if is_dark else "#334155"
    theme_button_hover = "#334155" if is_dark else "#475569"
    theme_button_text = "#f8fafc"
    toggle_glow = "rgba(250, 204, 21, 0.4)" if is_dark else "rgba(14, 116, 144, 0.25)"

    st.markdown(
        f"""
        <style>
        .stApp {{
            background: {theme_bg};
            color: {theme_fg};
        }}
        .stApp .stMain, .stApp .main .block-container {{
            background: {theme_bg};
            color: {theme_fg};
        }}
        .stApp [data-testid="stSidebar"] {{
            background: {theme_panel};
            border-right: 1px solid {theme_border};
        }}
        .stApp p, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
        .stApp .stMarkdown, .stApp .stAlert > div {{
            color: {theme_fg};
        }}
        .stApp .stButton > button,
        .stApp button[data-testid^="stBaseButton-"] {{
            background: {theme_button} !important;
            color: {theme_button_text} !important;
            border: 1px solid {theme_border} !important;
            border-radius: 8px !important;
        }}
        .stApp .stButton > button:hover,
        .stApp button[data-testid^="stBaseButton-"]:hover {{
            background: {theme_button_hover} !important;
            color: {theme_button_text} !important;
            border-color: {theme_border} !important;
        }}
        .stApp button[data-testid^="stBaseButton-"] * {{
            color: {theme_button_text} !important;
        }}
        .stApp .stTextInput input, .stApp .stTextArea textarea, .stApp .stNumberInput input,
        .stApp .stSelectbox div[data-baseweb="select"] > div, .stApp .stDateInput > div,
        .stApp .stMultiSelect div[data-baseweb="select"] > div {{
            background: {theme_panel};
            color: {theme_fg};
            border: 1px solid {theme_border};
        }}
        .top-nav {{
            position: sticky;
            top: 0;
            z-index: 999;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            padding: 0.7rem 0.75rem 0.8rem 0.75rem;
            margin: 0 -0.5rem 0.75rem -0.5rem;
            border-bottom: 1px solid {theme_border};
            background: {theme_panel};
            backdrop-filter: blur(10px);
        }}
        .brand-title {{
            color: {theme_fg};
            font-weight: 700;
            font-size: 1.1rem;
            white-space: nowrap;
        }}
        .top-nav + div[data-testid="stHorizontalBlock"] > div:last-child button {{
            position: relative !important;
            min-width: 56px !important;
            width: 56px !important;
            height: 30px !important;
            padding: 0 !important;
            margin-left: auto !important;
            border-radius: 999px !important;
            background: linear-gradient(135deg, #1e293b, #334155) !important;
            border: 1px solid {theme_border} !important;
            box-shadow: inset 0 1px 2px rgba(255,255,255,0.1), 0 4px 10px {toggle_glow} !important;
            transition: all 0.2s ease !important;
            overflow: hidden !important;
            display: flex !important;
            align-items: center !important;
            justify-content: flex-start !important;
            padding-left: 6px !important;
            font-size: 0.8rem !important;
            color: #f8fafc !important;
        }}
        .top-nav + div[data-testid="stHorizontalBlock"] > div:last-child button::before {{
            content: "";
            position: absolute;
            width: 20px;
            height: 20px;
            border-radius: 50%;
            background: #f8fafc;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.3);
            left: 6px;
            top: 50%;
            transform: translateY(-50%);
            transition: all 0.2s ease;
        }}
        .top-nav + div[data-testid="stHorizontalBlock"] > div:last-child button:hover {{
            transform: translateY(-1px) !important;
            filter: brightness(1.08) !important;
            box-shadow: 0 6px 16px {toggle_glow} !important;
        }}
        .top-nav + div[data-testid="stHorizontalBlock"] > div:last-child button span {{
            position: relative;
            z-index: 1;
            transform: translateX(22px);
            font-size: 0.8rem;
            line-height: 1;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_navbar():
    from utils.settings_manager import resolve_theme_for_render

    theme = resolve_theme_for_render(st.session_state.get("theme", "system"))
    toggle_icon = "☀️" if theme == "dark" else "🌙"
    toggle_title = "Switch to light mode" if theme == "dark" else "Switch to dark mode"
    apply_global_theme()

    col_brand, col_toggle = st.columns([7, 1])
    with col_brand:
        st.markdown("<div class='top-nav'><div class='brand-title'>🚀 AI Career Assistant</div></div>", unsafe_allow_html=True)
    with col_toggle:
        if st.button(toggle_icon, key="theme_toggle", help=toggle_title, use_container_width=True):
            next_theme = "light" if theme == "dark" else "dark"
            st.session_state["theme"] = next_theme
            st.session_state["dark_mode"] = next_theme == "dark"
            st.rerun()
