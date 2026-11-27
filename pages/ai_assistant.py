import streamlit as st

from ai.career_assistant import generate_assistant_response
from components.navbar import render_navbar


def render_ai_assistant_page():
    render_navbar()
    st.title("AI Career Assistant")
    st.write("Ask for guidance about your next steps, focus areas, and job strategy.")

    role_options = [
        "Data Analyst",
        "Data Scientist",
        "Frontend Developer",
        "Backend Developer",
        "Full Stack Developer",
        "AI/ML Engineer",
        "Software Engineer",
    ]

    with st.form("ai_assistant_form", clear_on_submit=True):
        role = st.selectbox("Target role", role_options, index=0, key="assistant_target_role")

        skills_input = st.text_input(
            "Current skills",
            value="",
            key="assistant_current_skills",
            placeholder="Enter your current skills...",
            help="Enter comma-separated skills",
        )
        skills = [skill.strip() for skill in skills_input.split(",") if skill.strip()]

        question = st.text_area(
            "Ask the assistant",
            value="",
            key="assistant_question",
            placeholder="Ask anything about your target role...",
        )

        submitted = st.form_submit_button("Get Advice")

    if submitted:
        result = generate_assistant_response(role, skills, question)
        st.subheader("Assistant Response")
        st.write(result["answer"])

        st.write("### Suggested Actions")
        for item in result["suggestions"]:
            st.markdown(f"- {item}")


if __name__ == "__main__":
    render_ai_assistant_page()
