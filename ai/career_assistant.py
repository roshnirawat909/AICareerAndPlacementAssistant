def generate_assistant_response(role: str, skills: list, question: str):
    skill_text = ", ".join(skills) if skills else "your current skills"
    role_name = role or "your target role"
    question_text = (question or "").strip()
    question_lower = question_text.lower()

    if not question_text:
        question_text = f"What should I do next for {role_name}?"

    if any(keyword in question_lower for keyword in ["interview", "mock", "behavioral", "technical"]):
        answer = (
            f"For your interview question about {role_name}, the best move is to connect your current profile ({skill_text}) to real examples from your work. "
            f"Frame your answer around the problem, the action you took, and the outcome you delivered, because employers want evidence of impact, not just a list of tools."
        )
        suggestions = [
            f"Prepare 3 STAR stories that show your strongest skills for {role_name}.",
            "Rehearse common technical questions and explain decisions clearly.",
            "Review your resume and turn each bullet into a concise impact statement.",
        ]
    elif any(keyword in question_lower for keyword in ["project", "portfolio", "build", "create"]):
        answer = (
            f"Your portfolio question points toward a practical plan: build one project that demonstrates {skill_text} in a real business context for {role_name}. "
            "Choose a project that solves a believable problem, clearly explains the workflow, and showcases the most relevant part of your skill set."
        )
        suggestions = [
            f"Build a project directly tied to the responsibilities of a {role_name} role.",
            "Document your process, assumptions, and measurable results in a clean portfolio summary.",
            "Add a short explanation of the tools, trade-offs, and decisions behind the project.",
        ]
    elif any(keyword in question_lower for keyword in ["salary", "career", "growth", "path", "future"]):
        answer = (
            f"For your career-planning question, the smartest next step is to align {skill_text} with the highest-value tasks in a {role_name} role. "
            "Use your current strengths as momentum, then target the skills that increase your market value and long-term growth in this field."
        )
        suggestions = [
            f"Map your current skills to the typical responsibilities of a {role_name} role.",
            "Identify the highest-demand skill gaps and prioritize them next.",
            "Set a 30- to 90-day roadmap to improve your strongest earning and promotion levers.",
        ]
    elif any(keyword in question_lower for keyword in ["resume", "cv", "application"]):
        answer = (
            f"For a resume-focused question, make your experience speak directly to {role_name}. "
            f"Turn your current strengths ({skill_text}) into action-based bullet points that show scope, tools, and measurable impact for the role you want."
        )
        suggestions = [
            "Rewrite your bullets to start with action verbs and measurable outcomes.",
            f"Match your experience to the key requirements of a {role_name} position.",
            "Add one project or quantifiable result that clearly supports your career target.",
        ]
    elif any(keyword in question_lower for keyword in ["study", "learn", "improve", "skill", "practice"]):
        answer = (
            f"Since your question is about learning and skill growth, focus on the gap between {skill_text} and the core expectations of {role_name}. "
            "Pick the top 2 or 3 capabilities that create the biggest improvement in your readiness, then build a weekly plan around them."
        )
        suggestions = [
            f"Choose the 2 strongest skills to improve first for {role_name}.",
            "Practice with small exercises before moving into larger projects.",
            "Review your progress weekly and adjust the roadmap based on outcomes.",
        ]
    else:
        answer = (
            f"Based on your question, a strong next move for {role_name} is to use your current strengths ({skill_text}) in a more focused way. "
            f"Turn that into a short action plan: identify the most relevant skills, practice them in realistic tasks, and measure your improvement against the role requirements."
        )
        suggestions = [
            f"Define the top responsibilities of a {role_name} role and compare them with your strengths.",
            "Pick one real task or scenario that matches the role and practice it consistently.",
            "Track progress by checking whether your skill set is moving closer to the job requirements.",
        ]

    return {
        "answer": answer,
        "suggestions": suggestions,
    }
