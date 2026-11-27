import streamlit as st

from components.navbar import render_navbar
from database.database import SessionLocal
from database.models import CareerRecommendation


def render_saved_recommendations_page():
    render_navbar()
    st.title("Saved Career Recommendations")

    if not st.session_state.get("logged_in", False):
        st.info("Log in to view your saved career recommendations.")
        return

    db = SessionLocal()
    try:
        recommendations = (
            db.query(CareerRecommendation)
            .filter(CareerRecommendation.user_id == st.session_state.user_id)
            .order_by(CareerRecommendation.created_at.desc(), CareerRecommendation.id.desc())
            .all()
        )
        saved_recommendations = [
            {
                "target_role": item.target_role,
                "match_percentage": item.match_percentage,
                "explanation": item.explanation,
                "next_steps": item.next_steps,
                "created_at": item.created_at.strftime("%B %d, %Y") if item.created_at else "Date unavailable",
            }
            for item in recommendations
        ]
    finally:
        db.close()

    if not saved_recommendations:
        st.info("You have no saved career recommendations yet.")
        return

    for index, recommendation in enumerate(saved_recommendations):
        with st.expander(
            f"{recommendation['target_role']} · {recommendation['created_at']}",
            expanded=index == 0,
        ):
            st.metric("Match Percentage", f"{recommendation['match_percentage'] or 0}%")
            if recommendation["explanation"]:
                st.write(recommendation["explanation"])
            if recommendation["next_steps"]:
                st.write(f"Next steps: {recommendation['next_steps']}")


if __name__ == "__main__":
    render_saved_recommendations_page()