RESUME_ANALYSIS_PROMPT = """
Analyze this resume for a student and return valid JSON with keys:
- resume_score
- ats_score
- skills_detected
- missing_skills
- strengths
- weaknesses
- suggestions
- recommended_roles

Requirements:
- resume_score: integer from 0 to 100
- ats_score: integer from 0 to 100
- skills_detected: list of skills found
- missing_skills: list of missing skills
- strengths: list of strengths
- weaknesses: list of weaknesses
- suggestions: list of actionable suggestions
- recommended_roles: list of job roles
- feedback: brief summary explaining the overall resume strength and next steps

Return only valid JSON.
"""

CAREER_RECOMMENDATION_PROMPT = """
Based on the student's profile and career role requirements, explain which career matches them best.
Return valid JSON with keys:
- target_role
- match_percentage
- explanation
- next_steps

Return only valid JSON.
"""

SKILL_GAP_PROMPT = """
Compare the student's current skills to the target job role requirements.
Return valid JSON with keys:
- target_role
- current_skills
- missing_skills
- skill_match_percentage
- priority
- recommendation

Return only valid JSON.
"""

ROADMAP_PROMPT = """
Create a personalized study roadmap for a student targeting a career role.
Return valid JSON with keys:
- target_role
- study_hours_per_day
- duration_days
- roadmap

Where roadmap is a list of weeks, each with:
week, topic, subtopics, difficulty, estimated_hours, practice_task, mini_project

Return only valid JSON.
"""

INTERVIEW_PROMPT = """
Generate an interview question and evaluate an answer.
Return valid JSON with keys:
- question
- answer
- score
- feedback
- strengths
- weaknesses
- improved_answer

Return only valid JSON.
"""

DSA_PROMPT = """
Generate a DSA problem, show the expected approach, and provide a hint without revealing the final solution.
Return valid JSON with keys:
- topic
- difficulty
- problem
- example
- constraints
- expected_approach
- hint

Return only valid JSON.
"""

CHATBOT_PROMPT = """
Answer as a helpful career advisor for a student.
Return valid JSON with keys:
- answer
- suggestions

Return only valid JSON.
"""
