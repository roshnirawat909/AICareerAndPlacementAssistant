import streamlit as st

from ai.job_matcher import match_jobs_for_profile
from components.navbar import render_navbar


def render_jobs_page():
    render_navbar()
    st.title("Job Recommendations")
    st.write("See which jobs best match your current profile and skill set.")

    skills_input = st.text_input(
        "Your skills",
        value="",
        placeholder="Enter your skills here",
        help="Enter comma-separated skills",
    )
    skills = [skill.strip() for skill in skills_input.split(",") if skill.strip()]

    if st.button("Find Matching Jobs"):
        if not skills:
            st.warning("Please enter at least one skill before searching for jobs.")
            return

        jobs = match_jobs_for_profile(skills, limit=5)
        if not jobs:
            st.warning("No strong matches were found. Try adding more relevant skills.")
            return

        for job in jobs:
            st.subheader(job["title"])
            st.write(f"Company: {job['company']}")
            st.write(f"Location: {job['location']}")
            st.metric("Match", f"{job['match_percentage']}%")
            st.write(job["match_summary"])
            st.write(f"Required skills: {', '.join(job['required_skills'])}")
            st.markdown("---")


if __name__ == "__main__":
    render_jobs_page()
