import streamlit as st

from components.navbar import render_navbar
from database.crud import save_career_recommendation
from database.database import SessionLocal
from ml.recommendation_engine import recommend_roles_for_profile


def render_career_recommendation_page():
    render_navbar()
    st.title("Career Recommendation")
    st.write("Get personalized job-role matches based on your current skills and profile.")

    if not st.session_state.get("logged_in", False):
        st.warning("Please register or login to save personalized career recommendations.")

    with st.form("career_match_form", clear_on_submit=True):
        selected_skills = st.text_input(
            "Enter Your Skills",
            value="",
            key="career_match_skills",
            placeholder="Enter comma-separated skills...",
            help="Example: python, sql, pandas, machine learning, communication",
        )
        submitted = st.form_submit_button("Analyze Career Match")

    skill_list = [item.strip() for item in selected_skills.split(",") if item.strip()]

    if submitted:
        if not skill_list:
            st.session_state.pop("career_match_results", None)
            st.session_state.pop("career_match_analyzed_skills", None)
            st.session_state.pop("career_match_saved", None)
            st.warning("Enter at least one skill to analyze your career match.")
        else:
            with st.spinner("Analyzing your skill profile..."):
                st.session_state["career_match_results"] = recommend_roles_for_profile(skill_list)
            st.session_state["career_match_analyzed_skills"] = skill_list
            st.session_state["career_match_saved"] = False

    results = st.session_state.get("career_match_results", [])
    analyzed_skills = st.session_state.get("career_match_analyzed_skills", [])

    if results:
        for result in results:
            st.markdown(f"### {result['target_role']}")
            st.progress(min(100, max(0, int(result["match_percentage"]))))
            st.metric("Match Percentage", f"{result['match_percentage']}%")
            st.write(result["explanation"])
            st.write(f"Next steps: {result['next_steps']}")
            st.markdown("---")

        if st.session_state.get("logged_in", False):
            if st.session_state.get("career_match_saved", False):
                st.success("Career recommendation saved successfully.")
            elif st.button("Save Recommendation"):
                db = SessionLocal()
                try:
                    top_result = results[0]
                    save_career_recommendation(
                        db,
                        user_id=st.session_state.user_id,
                        target_role=top_result["target_role"],
                        match_percentage=top_result["match_percentage"],
                        explanation=top_result["explanation"],
                        next_steps=top_result["next_steps"],
                    )
                    st.session_state["career_match_saved"] = True
                    st.success("Career recommendation saved successfully.")
                finally:
                    db.close()

    st.page_link("pages/saved_recommendations.py", label="View Saved Recommendations")

    if analyzed_skills:
        st.subheader("Suggested Roles")
        suggested = recommend_roles_for_profile(analyzed_skills)
        for item in suggested:
            st.write(f"- {item['target_role']} ({item['match_percentage']}% match)")


if __name__ == "__main__":
    render_career_recommendation_page()
