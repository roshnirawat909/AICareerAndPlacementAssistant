import os

import streamlit as st

from ai.resume_ai import analyze_resume
from components.navbar import render_navbar
from database.crud import save_resume_analysis
from database.database import SessionLocal


def _safe_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    if isinstance(value, tuple):
        return list(value)
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped or stripped in {"[]", "None", "null"}:
            return []
        return [item.strip().strip("'\"") for item in stripped.strip("[]").split(",") if item.strip()]
    return [str(value)]


def _build_feedback(result):
    if result.get("feedback"):
        return result["feedback"]

    suggestions = _safe_list(result.get("suggestions"))
    strengths = _safe_list(result.get("strengths"))
    missing = _safe_list(result.get("missing_skills"))
    roles = _safe_list(result.get("recommended_roles"))
    role_hint = roles[0] if roles else "your target role"

    if suggestions:
        return suggestions[0]
    if strengths:
        return f"Your resume already shows strengths in {', '.join(strengths[:2])}. Focus on improving role alignment and quantifying impact for {role_hint}."
    if missing:
        return f"Your resume is promising, but it should better reflect {', '.join(missing[:2])} to fit {role_hint}."
    return "Your resume is generally well-structured. Add measurable outcomes and role-specific keywords to improve positioning."


def render_resume_analyzer():
    render_navbar()
    st.title("AI Resume Analyzer")
    st.write("Upload a PDF resume to get skill insights, ATS suggestions, and role recommendations.")

    if not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY") == "your_groq_api_key_here":
        st.warning(
            "AI analysis is unavailable because GROQ_API_KEY is missing or still set to the sample value. "
            "Add a valid key to your .env file and restart the app to enable skills, strengths, weaknesses, suggestions, and recommended roles."
        )

    uploaded_file = st.file_uploader("Upload Resume (PDF only)", type=["pdf"])

    if uploaded_file is not None:
        if uploaded_file.size > 2_000_000:
            st.error("File size must be less than 2 MB.")
            return

        path = f"resume_{uploaded_file.name}"
        with open(path, "wb") as file:
            file.write(uploaded_file.getvalue())

        with st.spinner("Analyzing your resume..."):
            result = analyze_resume(path)

        if isinstance(result, dict) and "error" in result:
            st.error(result["error"])
            return

        result["feedback"] = _build_feedback(result)

        result_sections = {
            "missing_skills": _safe_list(result.get("missing_skills")),
            "strengths": _safe_list(result.get("strengths")),
            "weaknesses": _safe_list(result.get("weaknesses")),
            "suggestions": _safe_list(result.get("suggestions")),
            "recommended_roles": _safe_list(result.get("recommended_roles")),
        }

        if all(not value for value in result_sections.values()):
            st.warning(
                "The AI returned no resume insights. This usually means the uploaded PDF has little readable text or the Groq API key is invalid. "
                "Please upload a clearer resume or configure a valid GROQ_API_KEY."
            )

        st.success("Resume analysis completed.")
        st.info(result["feedback"])
        st.metric("Resume Score", f"{result.get('resume_score', 0)}/100")
        st.metric("ATS Score", f"{result.get('ats_score', 0)}/100")

        st.subheader("Skills Detected")
        st.write(result.get("skills_detected", []))

        st.subheader("Missing Skills")
        st.write(result_sections["missing_skills"])

        st.subheader("Strengths")
        st.write(result_sections["strengths"])

        st.subheader("Weaknesses")
        st.write(result_sections["weaknesses"])

        st.subheader("Suggestions")
        st.write(result_sections["suggestions"])

        st.subheader("Recommended Roles")
        st.write(result_sections["recommended_roles"])

        st.session_state["last_resume_analysis"] = {
            "file_name": uploaded_file.name,
            "path": path,
            "result": result,
        }

        col_save, col_saved = st.columns(2)
        with col_save:
            if st.session_state.get("logged_in", False):
                if st.button("Save Analysis", type="primary"):
                    db = SessionLocal()
                    try:
                        with st.spinner("Saving analysis to database..."):
                            saved_record = save_resume_analysis(
                                db=db,
                                user_id=st.session_state.user_id,
                                file_name=uploaded_file.name,
                                file_path=path,
                                extracted_text=result.get("resume_text", ""),
                                ats_score=result.get("ats_score", 0),
                                skills_detected=str(result.get("skills_detected", [])),
                                missing_skills=str(result_sections["missing_skills"]),
                                strengths=str(result_sections["strengths"]),
                                weaknesses=str(result_sections["weaknesses"]),
                                suggestions=str(result_sections["suggestions"]),
                                recommended_roles=str(result_sections["recommended_roles"]),
                                resume_score=result.get("resume_score", 0),
                                feedback=result["feedback"],
                            )
                        st.session_state["selected_resume_analysis_id"] = saved_record.id
                        st.success("Resume analysis saved successfully.")
                        st.session_state.current_page = "saved_analyses"
                        st.rerun()
                        return
                    except Exception as exc:
                        st.error(f"Unable to save this analysis: {exc}")
                    finally:
                        db.close()
            else:
                st.info("Create a free account to save your resume analysis and track your progress.")

        with col_saved:
            if st.button("View Saved Analyses"):
                st.session_state.current_page = "saved_analyses"
                st.rerun()


if __name__ == "__main__":
    render_resume_analyzer()
