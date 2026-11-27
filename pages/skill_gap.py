import streamlit as st

from components.navbar import render_navbar
from ml.recommendation_engine import analyze_skill_gap


def render_skill_gap_page():
    render_navbar()
    st.title("Skill Gap Analysis")
    st.write("Compare your current skills with a target role and identify the highest-priority gaps.")

    if "skill_gap_current_skills" not in st.session_state:
        default_skills = ""
        if st.session_state.get("logged_in", False):
            from database.models import Profile
            from database.database import SessionLocal

            db = SessionLocal()
            try:
                profile = db.query(Profile).filter(Profile.user_id == st.session_state.user_id).first()
                if profile and profile.skills:
                    default_skills = profile.skills
            finally:
                db.close()
        st.session_state["skill_gap_current_skills"] = default_skills

    if "skill_gap_result" not in st.session_state:
        st.session_state["skill_gap_result"] = None

    if st.session_state.get("skill_gap_clear_input"):
        st.session_state["skill_gap_current_skills"] = ""
        st.session_state["skill_gap_clear_input"] = False

    current_skills = st.text_input(
        "Your current skills",
        key="skill_gap_current_skills",
        placeholder="Enter your current skills separated by commas",
    )
    target_role = st.selectbox(
        "Target role",
        [
            "Data Analyst",
            "Data Scientist",
            "Frontend Developer",
            "Backend Developer",
            "Full Stack Developer",
            "AI/ML Engineer",
            "Software Engineer",
            "Product Analyst",
        ],
    )

    if st.button("Analyze Skill Gap"):
        skills = [skill.strip() for skill in current_skills.split(",") if skill.strip()]
        result = analyze_skill_gap(skills, target_role)
        st.session_state["skill_gap_result"] = result
        st.session_state["skill_gap_clear_input"] = True
        st.rerun()

    result = st.session_state.get("skill_gap_result")
    if result is not None:
        st.subheader(f"{target_role} match")
        st.metric("Skill Match", f"{result['skill_match_percentage']}%")
        st.write(f"Priority: {result['priority']}")

        st.write("### Missing Skills")
        if result["missing_skills"]:
            for skill in result["missing_skills"]:
                st.markdown(f"- {skill}")
        else:
            st.success("You already match most of the target role requirements.")

        st.write("### Recommendation")
        st.write(result["recommendation"])

        st.write("### Current Skills")
        for skill in result["current_skills"]:
            st.markdown(f"- {skill}")


if __name__ == "__main__":
    render_skill_gap_page()
