import os
import unittest
from unittest.mock import patch

from database.database import SessionLocal
from ml.recommendation_engine import analyze_skill_gap, build_learning_roadmap, recommend_roles_for_profile


class RecommendationEngineTests(unittest.TestCase):
    def test_recommend_roles_for_profile_returns_ranked_roles(self):
        results = recommend_roles_for_profile(["python", "sql", "pandas", "flask", "docker"], limit=3)

        self.assertIsInstance(results, list)
        self.assertGreaterEqual(len(results), 1)
        self.assertIn("target_role", results[0])
        self.assertIn("match_percentage", results[0])
        self.assertIn("explanation", results[0])

    def test_analyze_skill_gap_returns_missing_skills(self):
        result = analyze_skill_gap(["python", "sql"], "Data Analyst")

        self.assertIn("target_role", result)
        self.assertIn("current_skills", result)
        self.assertIn("missing_skills", result)
        self.assertIn("skill_match_percentage", result)
        self.assertIsInstance(result["missing_skills"], list)

    def test_learning_roadmap_builds_weekly_plan(self):
        roadmap = build_learning_roadmap("Full Stack Developer", study_hours_per_day=2, duration_days=30)

        self.assertEqual(roadmap["target_role"], "Full Stack Developer")
        self.assertIn("roadmap", roadmap)
        self.assertGreater(len(roadmap["roadmap"]), 0)

    def test_save_learning_roadmap_persists_record(self):
        from database.crud import save_learning_roadmap

        db = SessionLocal()
        try:
            saved = save_learning_roadmap(
                db,
                user_id=1,
                target_role="Backend Developer",
                study_hours_per_day="2",
                duration_days=30,
                roadmap_json='[{"week": 1, "topic": "Python"}]',
            )
            self.assertIsNotNone(saved)
            self.assertEqual(saved.target_role, "Backend Developer")
        finally:
            db.close()

    def test_generate_interview_result_returns_scored_feedback(self):
        from ai.interview_ai import generate_interview_result

        result = generate_interview_result(
            role="Software Engineer",
            mode="technical",
            question="Explain the difference between a list and a set in Python.",
            answer="A list keeps order and allows duplicates, while a set stores unique values without order.",
        )

        self.assertIn("question", result)
        self.assertIn("score", result)
        self.assertIn("feedback", result)
        self.assertIn("strengths", result)

    def test_interview_question_flow_advances_to_next_question(self):
        from pages.interview import (
            advance_interview_index,
            build_interview_question_bank,
            get_interview_reference_answer,
        )

        for role in (
            "Software Engineer",
            "Data Analyst",
            "Data Scientist",
            "Backend Developer",
            "Frontend Developer",
            "Full Stack Developer",
            "AI/ML Engineer",
        ):
            for mode in ("technical", "hr", "project", "full"):
                questions = build_interview_question_bank(role, mode)
                self.assertTrue(all(get_interview_reference_answer(question) for question in questions))

        questions = build_interview_question_bank("Software Engineer", "technical")
        self.assertGreater(len(questions), 1)
        self.assertIn("Explain", questions[0])
        self.assertEqual(advance_interview_index(0, len(questions)), 1)
        self.assertEqual(advance_interview_index(len(questions) - 1, len(questions)), len(questions) - 1)

    def test_saving_interview_question_prevents_duplicates_for_guest(self):
        from pages.interview import save_interview_question

        session_state = {}
        args = (0, "Software Engineer", "technical", "A sample interview question", session_state)

        self.assertTrue(save_interview_question(*args))
        self.assertFalse(save_interview_question(*args))
        self.assertEqual(len(session_state["interview_guest_saved_questions"]), 1)

    def test_saving_interview_question_persists_for_logged_in_user(self):
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker

        import pages.interview as interview_page
        from database.database import Base
        from database.models import User

        engine = create_engine("sqlite://")
        Base.metadata.create_all(bind=engine)
        test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
        db = test_session()
        try:
            user = User(full_name="Interview Test", email="interview-test@example.com", password_hash="test")
            db.add(user)
            db.commit()
            user_id = user.id
        finally:
            db.close()

        try:
            with patch.object(interview_page, "SessionLocal", test_session):
                args = (user_id, "Software Engineer", "technical", "Persisted interview question", {})
                self.assertTrue(interview_page.save_interview_question(*args))
                self.assertFalse(interview_page.save_interview_question(*args))
                saved = interview_page.get_saved_interview_questions(user_id, {})
                self.assertEqual(len(saved), 1)
                self.assertEqual(saved[0]["question"], "Persisted interview question")
        finally:
            engine.dispose()

    def test_save_interview_answer_keeps_previous_answer_and_advances(self):
        from pages.interview import save_interview_answer, advance_interview_index

        session_state = {"interview_saved_answers": {}}
        saved = save_interview_answer(
            session_state,
            question_index=0,
            role="Software Engineer",
            mode="technical",
            question="Explain a technical concept you have used recently.",
            answer="I recently used lists and sets in Python to process user records.",
        )

        self.assertIn("score", saved)
        self.assertEqual(session_state["interview_saved_answers"][0]["answer"], "I recently used lists and sets in Python to process user records.")
        self.assertEqual(advance_interview_index(0, 2), 1)
        self.assertEqual(session_state["interview_saved_answers"][0]["question"], "Explain a technical concept you have used recently.")

    def test_analyze_resume_uses_local_fallback_when_groq_key_missing(self):
        from ai.resume_ai import analyze_resume

        with patch.dict(os.environ, {"GROQ_API_KEY": ""}, clear=True):
            result = analyze_resume(
                "sample.pdf",
                resume_text="Python, SQL, React, and project experience in dashboard design and API development.",
            )

        self.assertIn("skills_detected", result)
        self.assertTrue(result["skills_detected"])
        self.assertTrue(result["missing_skills"])
        self.assertTrue(result["strengths"])
        self.assertTrue(result["weaknesses"])
        self.assertTrue(result["suggestions"])
        self.assertTrue(result["recommended_roles"])

    def test_generate_career_assistant_response_returns_advice(self):
        from ai.career_assistant import generate_assistant_response

        result = generate_assistant_response(
            role="Data Analyst",
            skills=["python", "sql", "excel"],
            question="What should I focus on next?",
        )

        self.assertIn("answer", result)
        self.assertIn("suggestions", result)

    def test_generate_career_assistant_response_uses_question_content(self):
        from ai.career_assistant import generate_assistant_response

        first = generate_assistant_response(
            role="Data Analyst",
            skills=["python", "sql", "excel"],
            question="How can I prepare for SQL interviews?",
        )
        second = generate_assistant_response(
            role="Data Analyst",
            skills=["python", "sql", "excel"],
            question="What project should I build to get hired?",
        )

        self.assertNotEqual(first["answer"], second["answer"])
        self.assertNotEqual(first["suggestions"], second["suggestions"])

    def test_match_jobs_for_profile_returns_jobs(self):
        from ai.job_matcher import match_jobs_for_profile

        jobs = match_jobs_for_profile(["python", "sql", "excel"], limit=2)

        self.assertIsInstance(jobs, list)
        self.assertGreaterEqual(len(jobs), 1)
        self.assertIn("title", jobs[0])
        self.assertIn("match_percentage", jobs[0])

    def test_profile_settings_defaults_are_loaded_from_profile_model(self):
        from database.models import Profile
        from utils.settings_manager import get_profile_settings

        profile = Profile(
            user_id=1,
            email_notifications=False,
            dark_mode=False,
            study_alerts=True,
            daily_practice_reminder=True,
            weekly_progress_report=True,
            achievement_notifications=True,
            streak_alerts=True,
            reminder_time="19:00",
            practice_days="Monday,Tuesday,Wednesday,Thursday,Friday",
            daily_goal_minutes=20,
            questions_per_day=5,
            preferred_difficulty="Intermediate",
            preferred_topics="[\"Python\"]",
            timezone="UTC",
            theme="light",
        )

        settings = get_profile_settings(profile)

        self.assertFalse(settings["email_notifications"])
        self.assertFalse(settings["theme"] == "dark")
        self.assertTrue(settings["daily_practice_reminder"])
        self.assertEqual(settings["theme"], "light")

    def test_default_settings_match_spec_values(self):
        from utils.settings_manager import get_default_settings

        defaults = get_default_settings()

        self.assertEqual(defaults["questions_per_day"], 5)
        self.assertEqual(defaults["preferred_difficulty"], "Intermediate")
        self.assertEqual(defaults["theme"], "system")
        self.assertEqual(defaults["timezone"], "UTC")

    def test_guest_session_overrides_default_settings(self):
        from utils.settings_manager import get_default_settings, merge_session_settings

        defaults = get_default_settings()
        merged = merge_session_settings(
            defaults,
            {
                "theme": "dark",
                "questions_per_day": 12,
                "preferred_difficulty": "Advanced",
                "practice_days": ["Monday", "Wednesday", "Friday"],
                "timezone": "Asia/Kolkata",
            },
        )

        self.assertEqual(merged["theme"], "dark")
        self.assertEqual(merged["questions_per_day"], 12)
        self.assertEqual(merged["preferred_difficulty"], "Advanced")
        self.assertEqual(merged["practice_days"], ["Monday", "Wednesday", "Friday"])
        self.assertEqual(merged["timezone"], "Asia/Kolkata")

    def test_calculate_user_progress_returns_summary(self):
        from utils.progress_tracker import calculate_user_progress

        result = calculate_user_progress(
            profile_score=90,
            resume_score=82,
            skills_score=75,
            dsa_score=60,
            interview_score=78,
            learning_score=85,
        )

        self.assertIn("overall_progress", result)
        self.assertIn("breakdown", result)
        self.assertGreaterEqual(result["overall_progress"], 0)
        self.assertLessEqual(result["overall_progress"], 100)


if __name__ == "__main__":
    unittest.main()
