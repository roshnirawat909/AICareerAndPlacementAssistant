import streamlit as st

from components.charts import (
    dsa_performance_chart,
    interview_performance_chart,
    learning_progress_chart,
    skill_progress_chart,
)
from components.navbar import render_navbar
from utils.progress_tracker import calculate_user_progress


def render_dashboard():
    render_navbar()
    if not st.session_state.get("logged_in", False):
        st.warning("Please register or login to access your dashboard.")
        return

    st.title(f"Hello, {st.session_state.user_name} 👋")
    st.subheader("Your Placement Dashboard")

    progress = calculate_user_progress(
        profile_score=90,
        resume_score=82,
        skills_score=75,
        dsa_score=60,
        interview_score=78,
        learning_score=85,
    )

    cols = st.columns(6)
    metrics = [
        ("Resume Score", f"{progress['breakdown']['resume_score']}%"),
        ("Profile Completion", f"{progress['breakdown']['profile_score']}%"),
        ("Career Match", "87%"),
        ("Skills Completed", f"{progress['breakdown']['skills_score']}%"),
        ("Interview Score", f"{progress['breakdown']['interview_score']}%"),
        ("DSA Progress", f"{progress['breakdown']['dsa_score']}%"),
    ]

    for col, (label, value) in zip(cols, metrics):
        col.metric(label, value)

    st.markdown("---")
    st.subheader("Overall Learning Progress")
    st.progress(progress["overall_progress"] / 100)
    st.write(f"Overall progress: {progress['overall_progress']}%")

    st.subheader("Recommended career roles")
    roles = [
        "Full Stack Developer",
        "AI/ML Engineer",
        "Data Analyst",
        "Backend Developer",
    ]
    for role in roles:
        st.markdown(f"- {role}")

    st.subheader("Recommended next steps")
    st.write("Your next recommended skill: Advanced JavaScript")
    st.write("Focus area: Build one full-stack project and practice 2 DSA questions per day.")

    st.markdown("---")
    st.subheader("Progress Charts")
    chart1, chart2 = st.columns(2)
    with chart1:
        st.plotly_chart(skill_progress_chart(), use_container_width=True)
    with chart2:
        st.plotly_chart(learning_progress_chart(), use_container_width=True)

    chart3, chart4 = st.columns(2)
    with chart3:
        st.plotly_chart(interview_performance_chart(), use_container_width=True)
    with chart4:
        st.plotly_chart(dsa_performance_chart(), use_container_width=True)


if __name__ == "__main__":
    render_dashboard()
