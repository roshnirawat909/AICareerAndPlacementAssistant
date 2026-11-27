import ast

import streamlit as st

from components.navbar import render_navbar
from database.crud import delete_resume_analysis, get_resume_analyses
from database.database import SessionLocal


def _normalize_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value]
    if isinstance(value, tuple):
        return [str(item) for item in value]
    if isinstance(value, str):
        cleaned = value.strip()
        if not cleaned or cleaned in {"[]", "None", "null"}:
            return []
        try:
            parsed = ast.literal_eval(cleaned)
            if isinstance(parsed, list):
                return [str(item) for item in parsed]
        except (ValueError, SyntaxError):
            pass
        if cleaned.startswith("[") and cleaned.endswith("]"):
            cleaned = cleaned[1:-1]
        parts = [item.strip().strip("'\"") for item in cleaned.split(",")]
        return [item for item in parts if item]
    return [str(value)]


def _format_datetime(value):
    if not value:
        return "Date unavailable"
    try:
        return value.strftime("%b %d, %Y • %I:%M %p")
    except Exception:
        return str(value)


def _render_analysis_details(analysis):
    st.subheader(analysis.file_name or "Resume Analysis")
    st.caption(f"Saved on { _format_datetime(analysis.created_at) }")

    col_score, col_ats, col_role = st.columns([1, 1, 2])
    with col_score:
        st.metric("Resume Score", f"{analysis.resume_score or 0}/100")
    with col_ats:
        st.metric("ATS Score", f"{analysis.ats_score or 0}/100")
    with col_role:
        st.write(f"**Recommended Roles:** {', '.join(_normalize_list(analysis.recommended_roles)[:3]) if _normalize_list(analysis.recommended_roles) else 'Not available'}")

    if analysis.feedback:
        st.info(analysis.feedback)

    st.markdown("---")
    sections = [
        ("Skills Detected", _normalize_list(analysis.skills_detected)),
        ("Missing Skills", _normalize_list(analysis.missing_skills)),
        ("Strengths", _normalize_list(analysis.strengths)),
        ("Weaknesses", _normalize_list(analysis.weaknesses)),
        ("Suggestions", _normalize_list(analysis.suggestions)),
        ("Recommended Roles", _normalize_list(analysis.recommended_roles)),
    ]

    for title, items in sections:
        st.subheader(title)
        if items:
            for item in items:
                st.markdown(f"- {item}")
        else:
            st.write("No data available.")

    if analysis.extracted_text:
        st.markdown("---")
        with st.expander("View extracted resume text"):
            st.text_area("Resume Text", value=analysis.extracted_text, height=220, disabled=True)

    col_back, col_delete = st.columns([1, 1])
    with col_back:
        if st.button("Back to Saved Analyses"):
            st.session_state.pop("selected_resume_analysis_id", None)
            st.rerun()
    with col_delete:
        if st.button("Delete Analysis", type="secondary"):
            user_id = st.session_state.get("user_id") or 0
            db = SessionLocal()
            try:
                deleted = delete_resume_analysis(db, analysis.id, user_id)
                if deleted:
                    st.success("Saved analysis deleted.")
                    st.session_state.pop("selected_resume_analysis_id", None)
                    st.rerun()
                else:
                    st.error("Could not delete the selected analysis.")
            finally:
                db.close()


def render_saved_analyses_page():
    render_navbar()
    st.title("Saved Analyses")
    st.write("Review, search, filter, open, and delete your saved resume analyses.")

    user_id = st.session_state.get("user_id") or 0
    search_text = st.text_input("Search saved analyses", placeholder="Ex: Python, SQL, resume name, suggestion")
    filter_option = st.selectbox("Filter", ["All time", "Last 7 days", "Last 30 days", "Scores 80+"], index=0)

    days_map = {"All time": None, "Last 7 days": 7, "Last 30 days": 30, "Scores 80+": None}
    if filter_option == "Scores 80+":
        score_filter = 80
    else:
        score_filter = None

    db = SessionLocal()
    try:
        with st.spinner("Loading saved analyses..."):
            analyses = get_resume_analyses(db, user_id, search=search_text, days=days_map[filter_option])
    finally:
        db.close()

    if score_filter is not None:
        analyses = [analysis for analysis in analyses if (analysis.resume_score or 0) >= score_filter]

    if not analyses:
        st.info("No saved analyses match your current filters.")
        if st.button("Open Resume Analyzer"):
            st.session_state.current_page = "resume_analyzer"
            st.rerun()
        return

    selected_id = st.session_state.get("selected_resume_analysis_id")
    if selected_id is not None:
        selected_analysis = next((item for item in analyses if item.id == selected_id), None)
        if selected_analysis is not None:
            _render_analysis_details(selected_analysis)
            return
        st.session_state.pop("selected_resume_analysis_id", None)

    st.caption(f"{len(analyses)} saved analysis item(s)")
    for analysis in analyses:
        with st.container():
            st.markdown("---")
            col_name, col_score, col_ats, col_date, col_open, col_delete = st.columns([2.4, 1, 1, 1.2, 0.8, 0.8])
            with col_name:
                st.markdown(f"**{analysis.file_name or 'Resume'}**")
            with col_score:
                st.write(f"{analysis.resume_score or 0}/100")
            with col_ats:
                st.write(f"ATS {analysis.ats_score or 0}")
            with col_date:
                st.write(_format_datetime(analysis.created_at))
            with col_open:
                if st.button("Open", key=f"open_resume_{analysis.id}", use_container_width=True):
                    st.session_state["selected_resume_analysis_id"] = analysis.id
                    st.rerun()
            with col_delete:
                if st.button("Delete", key=f"delete_resume_{analysis.id}", use_container_width=True):
                    db = SessionLocal()
                    try:
                        ok = delete_resume_analysis(db, analysis.id, user_id)
                        if ok:
                            st.success("Analysis deleted.")
                            st.rerun()
                        else:
                            st.error("Unable to delete the selected analysis.")
                    finally:
                        db.close()

    col_analyzer, col_refresh = st.columns(2)
    with col_analyzer:
        if st.button("Open Resume Analyzer"):
            st.session_state.current_page = "resume_analyzer"
            st.rerun()
    with col_refresh:
        if st.button("Refresh"):
            st.rerun()


if __name__ == "__main__":
    render_saved_analyses_page()
