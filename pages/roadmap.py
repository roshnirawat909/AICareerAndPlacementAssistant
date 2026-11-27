import json

import streamlit as st

from components.navbar import render_navbar
from database.crud import save_learning_roadmap
from database.database import SessionLocal
from ml.recommendation_engine import build_learning_roadmap


def render_roadmap_page():
    render_navbar()
    st.title("Personalized Learning Roadmap")
    st.write("Generate a focused plan to reach your target role with consistent daily study hours.")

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

    study_hours = st.slider("Study hours per day", min_value=1, max_value=6, value=2)
    duration_days = st.slider("Plan duration in days", min_value=14, max_value=120, value=30)

    if st.button("Generate Roadmap"):
        roadmap = build_learning_roadmap(target_role, study_hours, duration_days)
        st.session_state["generated_roadmap"] = roadmap

    roadmap = st.session_state.get("generated_roadmap")
    if roadmap:
        st.subheader(f"Roadmap for {roadmap['target_role']}")
        st.write(f"Study hours/day: {roadmap['study_hours_per_day']}")
        st.write(f"Duration: {roadmap['duration_days']} days")

        for week in roadmap["roadmap"]:
            with st.expander(f"Week {week['week']}: {week['topic']}"):
                st.write(f"Difficulty: {week['difficulty']}")
                st.write(f"Estimated hours: {week['estimated_hours']}")
                st.write("Subtopics:")
                for item in week["subtopics"]:
                    st.markdown(f"- {item}")
                st.write(f"Practice Task: {week['practice_task']}")
                st.write(f"Mini Project: {week['mini_project']}")

        if st.session_state.get("logged_in", False):
            if st.button("Save Roadmap"):
                db = SessionLocal()
                try:
                    save_learning_roadmap(
                        db,
                        user_id=st.session_state.user_id,
                        target_role=roadmap["target_role"],
                        study_hours_per_day=str(roadmap["study_hours_per_day"]),
                        duration_days=int(roadmap["duration_days"]),
                        roadmap_json=json.dumps(roadmap["roadmap"]),
                    )
                    st.success("Roadmap saved successfully.")
                finally:
                    db.close()
    else:
        st.info("Click Generate Roadmap to create a personalized study plan.")


if __name__ == "__main__":
    render_roadmap_page()
