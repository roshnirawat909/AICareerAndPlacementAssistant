import streamlit as st

from components.navbar import render_navbar


def render_home_page():
    render_navbar()
    st.markdown("## AI-Powered Career & Placement Assistant")
    st.markdown("### Build your skills. Improve your resume. Practice interviews. Prepare for your dream career.")

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Explore as Guest", use_container_width=True):
            st.session_state.current_page = "home"
            st.session_state.logged_in = False
            st.session_state.is_guest = True
            st.rerun()
    with col2:
        if st.button("Create Free Account", use_container_width=True):
            st.session_state.current_page = "register"
            st.rerun()
    with col3:
        if st.button("Login", use_container_width=True):
            st.session_state.current_page = "login"
            st.rerun()

    st.markdown("---")
    st.subheader("Career Tools")
    tool_col1, tool_col2 = st.columns(2)
    with tool_col1:
        if st.button("Career Recommendation", use_container_width=True):
            st.session_state.current_page = "career"
            st.rerun()
    with tool_col2:
        if st.button("Skill Gap Analysis", use_container_width=True):
            st.session_state.current_page = "skill_gap"
            st.rerun()

    st.markdown("---")
    st.subheader("Key Features")

    features = [
        "AI Resume Analyzer",
        "Career Recommendation",
        "Skill Gap Analysis",
        "Personalized Roadmap",
        "AI Mock Interview",
        "DSA Practice",
        "Job Recommendations",
        "AI Career Assistant",
    ]

    for feature in features:
        st.markdown(f"- {feature}")

    st.markdown("---")
    st.subheader("How it works")
    steps = [
        "Create your profile",
        "Upload your resume",
        "Analyze your skills",
        "Find skill gaps",
        "Get a personalized roadmap",
        "Practice interviews",
        "Track your progress",
    ]

    for idx, step in enumerate(steps, start=1):
        st.markdown(f"{idx}. {step}")

    st.markdown("---")
    st.warning("Create a free account to save your progress and get personalized career recommendations.")
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Register"):
            st.session_state.current_page = "register"
            st.rerun()
    with col_b:
        if st.button("Login"):
            st.session_state.current_page = "login"
            st.rerun()


if __name__ == "__main__":
    render_home_page()
