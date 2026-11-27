import ast

import streamlit as st
from sqlalchemy.orm import joinedload

from components.navbar import render_navbar
from database.database import SessionLocal
from database.models import Interview, SavedInterviewQuestion


def render_saved_interviews_page():
    render_navbar()
    st.title("Saved Interview Feedback")

    user_id = st.session_state.get("user_id") or 0

    db = SessionLocal()
    try:
        saved_questions = []
        if user_id > 0:
            saved_questions = (
                db.query(SavedInterviewQuestion)
                .filter(SavedInterviewQuestion.user_id == user_id)
                .order_by(SavedInterviewQuestion.created_at.desc(), SavedInterviewQuestion.id.desc())
                .all()
            )
        else:
            saved_questions = st.session_state.get("interview_guest_saved_questions", [])

        st.subheader("Saved Questions")
        if saved_questions:
            for item in saved_questions:
                if isinstance(item, dict):
                    role, mode, question = item["role"], item["mode"], item["question"]
                else:
                    role, mode, question = item.role, item.mode, item.question
                with st.expander(f"{role} • {mode}"):
                    st.write(question)
        else:
            st.info("You do not have any saved interview questions yet.")

        interviews = (
            db.query(Interview)
            .options(joinedload(Interview.answers))
            .filter(Interview.user_id == user_id)
            .order_by(Interview.created_at.desc(), Interview.id.desc())
            .all()
        )

        if not interviews:
            st.info("You do not have any saved interview feedback yet.")
            if st.button("Practice a new interview"):
                st.session_state.current_page = "interview"
                st.rerun()
            return

        for index, interview in enumerate(interviews):
            question_details = ""
            if interview.answers:
                question_details = interview.answers[0].question or "Interview question"

            with st.expander(
                f"{interview.category or 'Interview'} • {interview.mode or 'general'} • {interview.created_at.strftime('%B %d, %Y') if interview.created_at else 'Date unavailable'}",
                expanded=index == 0,
            ):
                st.metric("Score", f"{interview.overall_score or 0}/100")
                st.write(f"**Question:** {question_details}")

                if interview.recommendations:
                    st.write("**Feedback**")
                    st.write(interview.recommendations)

                if interview.strengths:
                    st.write("**Strengths**")
                    try:
                        items = ast.literal_eval(interview.strengths)
                    except (ValueError, SyntaxError):
                        items = [interview.strengths]
                    for item in items:
                        st.markdown(f"- {item}")

                if interview.weaknesses:
                    st.write("**Areas to Improve**")
                    try:
                        items = ast.literal_eval(interview.weaknesses)
                    except (ValueError, SyntaxError):
                        items = [interview.weaknesses]
                    for item in items:
                        st.markdown(f"- {item}")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Go to Interview Page"):
                st.session_state.current_page = "interview"
                st.rerun()
                return
        with col2:
            if st.button("Refresh"):
                st.rerun()

        st.markdown("---")
        if st.button("Open Interview Page"):
            st.session_state.current_page = "interview"
            st.rerun()
            return
    finally:
        db.close()


if __name__ == "__main__":
    render_saved_interviews_page()
