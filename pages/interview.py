import streamlit as st
from sqlalchemy.exc import IntegrityError

from ai.interview_ai import generate_interview_result
from components.navbar import render_navbar
from database.database import SessionLocal
from database.models import Interview, InterviewAnswer, SavedInterviewQuestion


INTERVIEW_REFERENCE_ANSWERS = {
    "Explain the difference between a list and a set in Python and when you would use each.": (
        "A list is ordered, indexable, and allows duplicates, so it works well when sequence and repeated "
        "values matter. A set stores unique hashable values and is useful for membership checks or removing "
        "duplicates; membership tests are typically faster than scanning a list."
    ),
    "Describe how you would optimize a slow SQL query in a production application.": (
        "I would first inspect query plans and production-safe metrics to find the expensive operation. "
        "Then I would check indexes, joins, filters, selected columns, and row counts, make one measured "
        "change at a time, and compare latency and resource use while confirming the results remain correct."
    ),
    "How would you design a scalable login system for a high-traffic web app?": (
        "I would use a managed or well-tested identity layer, salted password hashing such as Argon2 or "
        "bcrypt, TLS, rate limits, and secure session cookies with rotation and expiration. I would keep "
        "authentication stateless or use a scalable session store, add monitoring and recovery flows, and "
        "avoid logging credentials or tokens."
    ),
    "Explain a time you debugged a production issue and how you resolved it.": (
        "A strong response uses STAR: describe the impact, how you narrowed the issue using logs and "
        "metrics, the specific root cause, and the safest fix or rollback. Close with the measured result "
        "and a prevention step such as a regression test or alert. Replace this outline with a real example."
    ),
    "How would you investigate a sudden drop in monthly revenue using SQL and dashboards?": (
        "I would verify the metric definition and data freshness, then segment revenue by date, product, "
        "channel, and customer cohort. I would compare orders, conversion, average order value, refunds, "
        "and tracking changes, validate anomalies against source records, and summarize the likely driver "
        "with its impact and confidence."
    ),
    "Explain how you would validate whether a metric is trustworthy before presenting it to stakeholders.": (
        "I would confirm the metric's definition, source, time window, and exclusions, then check freshness, "
        "missingness, duplicates, and reconciliation against an independent source. I would test edge cases "
        "and historical trends, document assumptions, and clearly state any remaining limitations."
    ),
    "Describe a data cleaning workflow you would use for messy customer records.": (
        "I would profile the data first, preserve the raw source, and standardize types, whitespace, casing, "
        "and known formats. I would investigate missing values and duplicates using explicit business rules, "
        "validate the cleaned result with quality checks, and keep a reproducible log of changes."
    ),
    "How do you communicate an insight that contradicts the team’s current assumptions?": (
        "I would present the question, evidence, and method neutrally, including sample size and uncertainty. "
        "I would invite the team to check assumptions together, show alternative explanations, and recommend "
        "a small follow-up analysis or experiment rather than overstating a conclusion."
    ),
    "How do you evaluate whether a machine learning model is actually improving business outcomes?": (
        "I would connect model metrics to a defined business outcome and compare against a credible baseline. "
        "Where possible, I would run a controlled experiment, check guardrail metrics and segment effects, "
        "and evaluate costs and risks as well as statistical significance before recommending deployment."
    ),
    "Explain the trade-offs between bias and variance in model selection.": (
        "High bias means the model is too simple to capture important patterns and tends to underfit; high "
        "variance means it is too sensitive to training data and tends to overfit. I would use validation "
        "data or cross-validation, regularization, and an appropriate model capacity to balance generalization "
        "error for the actual task."
    ),
    "How would you handle missing data in a real-world dataset without introducing leakage?": (
        "I would first determine why values are missing and whether the pattern itself carries information. "
        "I would fit imputation rules using only the training split, apply those learned rules to validation "
        "and test data, consider missingness indicators, and compare approaches without using future or "
        "target-derived information."
    ),
    "Describe a project where you used experimentation to decide between candidate models.": (
        "I would explain the objective and baseline, how I split data to avoid leakage, and which metric "
        "matched the use case. I would compare candidate models under the same validation procedure, check "
        "stability and error patterns, and state why the final model was selected. Use a real project and "
        "report its measured outcome."
    ),
    "How would you design a REST API for a multi-tenant application?": (
        "I would define consistent resource-oriented endpoints and validate every request at the boundary. "
        "Tenant identity must come from trusted authentication context, and every query and authorization "
        "check must scope access to that tenant. I would also add pagination, versioning, rate limits, audit "
        "logging, and tests for cross-tenant access."
    ),
    "Explain how you would improve performance for a slow database-backed endpoint.": (
        "I would measure the endpoint and trace database time before changing it. Then I would inspect query "
        "plans, indexes, repeated queries, payload size, and connection-pool behavior; optimize the measured "
        "bottleneck; and verify latency, correctness, and load behavior with representative tests."
    ),
    "Describe how you secure user sessions and protect sensitive API data.": (
        "I would require TLS, use secure HttpOnly SameSite cookies or carefully managed short-lived tokens, "
        "rotate and expire sessions, and enforce authorization on every request. I would validate inputs, "
        "minimize sensitive data, protect secrets, rate-limit abuse, and avoid exposing credentials or "
        "personal data in logs."
    ),
    "How do you decide between synchronous and asynchronous processing in backend services?": (
        "I use synchronous processing when the caller needs an immediate result and the work has predictable "
        "latency. I choose asynchronous processing for long-running, bursty, or independently retryable work, "
        "using a durable queue, idempotent handlers, clear status reporting, and monitoring for failures."
    ),
    "How do you ensure a user interface remains accessible across different devices and screen sizes?": (
        "I start with semantic HTML and keyboard-accessible controls, visible focus, labels, and sufficient "
        "contrast. I use responsive layouts, test zoom and narrow screens, verify touch targets, and check "
        "with automated accessibility tools plus keyboard and screen-reader testing."
    ),
    "Explain how you optimize frontend performance when a page becomes slow to render.": (
        "I would profile the page to distinguish network, JavaScript, rendering, and data costs. Then I would "
        "address the largest bottleneck with techniques such as code splitting, reducing unnecessary renders, "
        "optimizing assets, or caching, and verify improvements using real-user or repeatable performance "
        "measurements."
    ),
    "Describe your approach to debugging a UI bug that only appears in production.": (
        "I would gather the affected browser, device, release, and steps to reproduce, then use privacy-safe "
        "logs and error monitoring to narrow the cause. I would compare production configuration and data "
        "with local behavior, add a focused regression test, and ship a small fix with monitoring or rollback "
        "ready."
    ),
    "How do you structure React components to keep state predictable and maintainable?": (
        "I keep state as close as possible to the components that own it, derive values rather than duplicating "
        "them, and separate reusable presentation from data or side-effect logic when that improves clarity. "
        "I define clear props, avoid unnecessary shared mutable state, and test important user-visible behavior."
    ),
    "How would you design a full-stack feature from UI to database while keeping the system maintainable?": (
        "I would clarify user needs and acceptance criteria, define the data model and API contract, and "
        "implement validation and authorization at the server boundary. I would build the UI around clear "
        "loading, success, and error states, add focused tests across layers, and release behind monitoring "
        "or a feature flag when appropriate."
    ),
    "Describe how you would handle a production issue that affects both frontend and backend systems.": (
        "I would assess user impact and stabilize service first, using monitoring to identify the failing "
        "boundary and coordinate a shared timeline with the team. I would trace a request across client and "
        "server logs, mitigate or roll back safely, then verify the fix end to end and document prevention "
        "actions."
    ),
    "What metrics do you monitor to protect application reliability and user experience?": (
        "I monitor latency percentiles, traffic, error rates, and saturation, along with availability and "
        "service-specific outcomes such as successful sign-ins or completed workflows. I use alerts tied to "
        "user impact, inspect trends by release and dependency, and avoid relying on averages alone."
    ),
    "How do you balance speed and quality when shipping new features in a team environment?": (
        "I agree on the user outcome and a clear minimum scope, then protect critical quality with review, "
        "automated tests, and observability. I make trade-offs explicit, split work into small releasable "
        "steps, and use feature flags or staged rollout to learn safely without hiding known risks."
    ),
    "How do you decide whether a problem is best solved with a heuristic, classical ML, or deep learning approach?": (
        "I start with the problem, available data, latency and interpretability needs, and a simple baseline. "
        "I choose the least complex approach that meets measured requirements: a heuristic for stable "
        "well-understood rules, classical ML for structured patterns, and deep learning when data and task "
        "complexity justify its cost."
    ),
    "Explain how you evaluate a model before deploying it to production.": (
        "I define task-appropriate metrics and a baseline, use splits that reflect the production setting, "
        "and check leakage, calibration, robustness, and subgroup performance. I also assess latency, "
        "resource use, and failure modes, then deploy gradually with monitoring and a rollback plan."
    ),
    "What steps do you take to prevent data leakage in an ML workflow?": (
        "I split data before fitting preprocessing, use time- or group-aware splits when needed, and fit "
        "feature transforms only on training data. I remove features that reveal the target or future "
        "information, keep the test set untouched during tuning, and audit the full pipeline for leakage."
    ),
    "Describe how you monitor a deployed model for drift and performance degradation.": (
        "I monitor input quality and distribution changes, prediction behavior, latency, and business "
        "outcomes; where labels arrive later, I track delayed model metrics. I compare by relevant segments, "
        "set actionable thresholds, investigate before retraining, and preserve rollback and model-version "
        "records."
    ),
    "Explain a technical concept you have used recently and why it mattered in your work.": (
        "Choose a concept relevant to the role, explain it in plain language, then give a concrete example "
        "of how you applied it and the result. A strong answer links the concept to a decision or measurable "
        "improvement rather than only defining terminology."
    ),
    "How do you approach debugging a complex issue when the root cause is not obvious?": (
        "I reproduce and scope the issue, gather evidence, and form testable hypotheses. I change one "
        "variable at a time, use logs, metrics, and a debugger to narrow the fault, then verify the fix with "
        "a regression test and monitor the affected behavior."
    ),
    "Describe a system design decision you made and the trade-offs involved.": (
        "Explain the requirements and constraints, outline the options you considered, and compare their "
        "reliability, complexity, cost, and performance. State why you chose one, how you validated it, and "
        "what you would revisit if the assumptions changed."
    ),
    "Tell me about yourself and why you are interested in this role.": (
        "Give a concise present-past-future summary: your relevant strengths, one achievement or experience "
        "that demonstrates them, and why this role and organization fit your next step. Keep it specific to "
        "the job and avoid repeating your entire resume."
    ),
    "Describe a challenge you handled in a team and how you contributed to the outcome.": (
        "Use STAR: set the team context, describe the challenge, explain your specific actions including "
        "communication or collaboration, and share the outcome. Be clear about your contribution while "
        "crediting teammates and what you learned."
    ),
    "What motivates you to learn new technologies and keep improving?": (
        "Connect your motivation to solving useful problems and improving outcomes. Give a recent example "
        "of how you learned a tool or concept, applied it in a project, and sought feedback or measured the "
        "result."
    ),
    "Walk me through a project you built and the impact it had.": (
        "Briefly describe the users and problem, your role, the key technical choices, and one difficult "
        "trade-off. Finish with the result using a measurable impact if available, and say what you would "
        "improve next."
    ),
    "What was the most difficult part of your most recent project and how did you solve it?": (
        "Choose a genuine technical or coordination challenge, explain why it was difficult, and describe "
        "the steps you personally took to investigate and resolve it. End with the outcome and the lesson "
        "you would carry into another project."
    ),
    "If you had to improve one project after launch, what would you change and why?": (
        "Use feedback or usage evidence to identify the improvement, explain how it would help users or "
        "reliability, and describe how you would prioritize and validate it. Acknowledge the original "
        "constraints and avoid presenting hindsight as an obvious mistake."
    ),
    "Tell me about a time you solved a meaningful problem in your work or studies.": (
        "Use STAR to explain the situation and why it mattered, the specific actions you took, and the "
        "outcome. Include evidence of impact where possible and reflect briefly on what you learned."
    ),
    "Describe a technical decision you made that had trade-offs, and how you justified it.": (
        "State the requirements, alternatives, and trade-offs, then explain the evidence or constraints that "
        "supported your choice. Describe how you communicated the decision, checked its results, and what "
        "would cause you to reconsider it."
    ),
    "How do you stay organized and communicate progress in a fast-moving team?": (
        "I break work into clear priorities and small milestones, keep tasks and risks visible, and share "
        "concise progress updates with early notice of blockers. I confirm ownership and expectations, "
        "adapt priorities with the team, and document decisions that others need."
    ),
}


def build_interview_question_bank(role: str, mode: str):
    role_questions = {
        "Software Engineer": [
            "Explain the difference between a list and a set in Python and when you would use each.",
            "Describe how you would optimize a slow SQL query in a production application.",
            "How would you design a scalable login system for a high-traffic web app?",
            "Explain a time you debugged a production issue and how you resolved it.",
        ],
        "Data Analyst": [
            "How would you investigate a sudden drop in monthly revenue using SQL and dashboards?",
            "Explain how you would validate whether a metric is trustworthy before presenting it to stakeholders.",
            "Describe a data cleaning workflow you would use for messy customer records.",
            "How do you communicate an insight that contradicts the team’s current assumptions?",
        ],
        "Data Scientist": [
            "How do you evaluate whether a machine learning model is actually improving business outcomes?",
            "Explain the trade-offs between bias and variance in model selection.",
            "How would you handle missing data in a real-world dataset without introducing leakage?",
            "Describe a project where you used experimentation to decide between candidate models.",
        ],
        "Backend Developer": [
            "How would you design a REST API for a multi-tenant application?",
            "Explain how you would improve performance for a slow database-backed endpoint.",
            "Describe how you secure user sessions and protect sensitive API data.",
            "How do you decide between synchronous and asynchronous processing in backend services?",
        ],
        "Frontend Developer": [
            "How do you ensure a user interface remains accessible across different devices and screen sizes?",
            "Explain how you optimize frontend performance when a page becomes slow to render.",
            "Describe your approach to debugging a UI bug that only appears in production.",
            "How do you structure React components to keep state predictable and maintainable?",
        ],
        "Full Stack Developer": [
            "How would you design a full-stack feature from UI to database while keeping the system maintainable?",
            "Describe how you would handle a production issue that affects both frontend and backend systems.",
            "What metrics do you monitor to protect application reliability and user experience?",
            "How do you balance speed and quality when shipping new features in a team environment?",
        ],
        "AI/ML Engineer": [
            "How do you decide whether a problem is best solved with a heuristic, classical ML, or deep learning approach?",
            "Explain how you evaluate a model before deploying it to production.",
            "What steps do you take to prevent data leakage in an ML workflow?",
            "Describe how you monitor a deployed model for drift and performance degradation.",
        ],
    }

    mode_questions = {
        "technical": [
            "Explain a technical concept you have used recently and why it mattered in your work.",
            "How do you approach debugging a complex issue when the root cause is not obvious?",
            "Describe a system design decision you made and the trade-offs involved.",
        ],
        "hr": [
            "Tell me about yourself and why you are interested in this role.",
            "Describe a challenge you handled in a team and how you contributed to the outcome.",
            "What motivates you to learn new technologies and keep improving?",
        ],
        "project": [
            "Walk me through a project you built and the impact it had.",
            "What was the most difficult part of your most recent project and how did you solve it?",
            "If you had to improve one project after launch, what would you change and why?",
        ],
        "full": [
            "Tell me about a time you solved a meaningful problem in your work or studies.",
            "Describe a technical decision you made that had trade-offs, and how you justified it.",
            "How do you stay organized and communicate progress in a fast-moving team?",
        ],
    }

    bank = role_questions.get(role, role_questions["Software Engineer"])
    mode_specific = mode_questions.get(mode, mode_questions["technical"])
    combined = bank[:2] + mode_specific + bank[2:]
    return combined[:5]


def advance_interview_index(current_index: int, total_questions: int):
    if total_questions <= 1:
        return 0
    if current_index >= total_questions - 1:
        return total_questions - 1
    return current_index + 1


def get_interview_reference_answer(question: str):
    return INTERVIEW_REFERENCE_ANSWERS.get(question, "")


def get_saved_interview_questions(user_id: int, session_state: dict):
    if user_id <= 0:
        return list(session_state.get("interview_guest_saved_questions", []))

    db = SessionLocal()
    try:
        saved_questions = (
            db.query(SavedInterviewQuestion)
            .filter(SavedInterviewQuestion.user_id == user_id)
            .order_by(SavedInterviewQuestion.created_at.desc(), SavedInterviewQuestion.id.desc())
            .all()
        )
        return [
            {"role": item.role, "mode": item.mode, "question": item.question, "created_at": item.created_at}
            for item in saved_questions
        ]
    finally:
        db.close()


def save_interview_question(user_id: int, role: str, mode: str, question: str, session_state: dict):
    if user_id <= 0:
        saved_questions = session_state.setdefault("interview_guest_saved_questions", [])
        if any(item["question"] == question for item in saved_questions):
            return False
        saved_questions.append({"role": role, "mode": mode, "question": question})
        return True

    db = SessionLocal()
    try:
        existing = (
            db.query(SavedInterviewQuestion)
            .filter(
                SavedInterviewQuestion.user_id == user_id,
                SavedInterviewQuestion.question == question,
            )
            .first()
        )
        if existing:
            return False

        db.add(SavedInterviewQuestion(user_id=user_id, role=role, mode=mode, question=question))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            duplicate = (
                db.query(SavedInterviewQuestion)
                .filter(
                    SavedInterviewQuestion.user_id == user_id,
                    SavedInterviewQuestion.question == question,
                )
                .first()
            )
            if duplicate:
                return False
            raise
        return True
    finally:
        db.close()


def save_interview_answer(session_state: dict, question_index: int, role: str, mode: str, question: str, answer: str):
    result = generate_interview_result(role=role, mode=mode, question=question, answer=answer)
    session_state.setdefault("interview_saved_answers", {})
    session_state["interview_saved_answers"][question_index] = {
        "question": question,
        "answer": answer,
        "result": result,
    }
    return result


def save_interview_session(user_id: int, role: str, mode: str, question: str, answer: str, result: dict):
    db = SessionLocal()
    try:
        interview = (
            db.query(Interview)
            .filter(Interview.user_id == user_id)
            .filter(Interview.category == role)
            .filter(Interview.mode == mode)
            .order_by(Interview.created_at.desc())
            .first()
        )

        if interview is None:
            interview = Interview(
                user_id=user_id,
                mode=mode,
                category=role,
                overall_score=result["score"],
                strengths=str(result["strengths"]),
                weaknesses=str(result["weaknesses"]),
                recommendations=result["feedback"],
            )
            db.add(interview)
            db.commit()
            db.refresh(interview)

        db.add(
            InterviewAnswer(
                interview_id=interview.id,
                question=question,
                answer=answer,
                score=result["score"],
                feedback=result["feedback"],
                strengths=str(result["strengths"]),
                weaknesses=str(result["weaknesses"]),
                improved_answer=result["improved_answer"],
            )
        )
        db.commit()
        return interview
    finally:
        db.close()


def render_interview_page():
    render_navbar()
    st.title("AI Mock Interview")
    st.write("Practice one question at a time and keep each answer saved as you move forward.")

    role = st.selectbox(
        "Select Role",
        [
            "Software Engineer",
            "Data Analyst",
            "Data Scientist",
            "Backend Developer",
            "Frontend Developer",
            "Full Stack Developer",
            "AI/ML Engineer",
        ],
    )

    mode = st.selectbox("Interview Mode", ["technical", "hr", "project", "full"])

    if (
        st.session_state.get("interview_role") != role
        or st.session_state.get("interview_mode") != mode
        or "interview_question_bank" not in st.session_state
    ):
        st.session_state.interview_role = role
        st.session_state.interview_mode = mode
        st.session_state.interview_question_bank = build_interview_question_bank(role, mode)
        st.session_state.interview_question_index = 0
        st.session_state.interview_saved_answers = {}
        st.session_state.interview_reference_answer_visible = False

    question_bank = st.session_state.get("interview_question_bank", [])
    question_index = st.session_state.get("interview_question_index", 0)
    question_index = min(max(question_index, 0), max(len(question_bank) - 1, 0))
    st.session_state.interview_question_index = question_index

    question = question_bank[question_index] if question_bank else ""
    question_number = question_index + 1
    total_questions = len(question_bank) if question_bank else 1

    if not question_bank:
        st.info("No interview questions are available for this role and mode yet.")
        return

    st.caption(f"Question {question_number} of {total_questions}")
    st.progress((question_number / total_questions) if total_questions else 0)
    st.subheader(question)

    saved_questions = get_saved_interview_questions(st.session_state.get("user_id") or 0, st.session_state)
    is_question_saved = any(item["question"] == question for item in saved_questions)
    reply_col, save_col, next_col = st.columns(3)
    with reply_col:
        if st.button(
            "Hide Answer" if st.session_state.get("interview_reference_answer_visible", False) else "Reply",
            key="interview_reply",
            use_container_width=True,
        ):
            st.session_state.interview_reference_answer_visible = not st.session_state.get(
                "interview_reference_answer_visible", False
            )
    with save_col:
        if st.button(
            "Saved" if is_question_saved else "Save",
            key="interview_save_question",
            disabled=is_question_saved,
            use_container_width=True,
        ):
            user_id = st.session_state.get("user_id") or 0
            if save_interview_question(user_id, role, mode, question, st.session_state):
                st.session_state.interview_question_saved_notice = question
                st.rerun()
            else:
                st.info("This question is already in your saved questions.")
    if st.session_state.get("interview_question_saved_notice") == question:
        st.success("Question saved to your saved questions.")
        st.session_state.interview_question_saved_notice = None
    with next_col:
        if st.button(
            "Next Question",
            key="interview_next_question",
            disabled=question_index >= total_questions - 1,
            use_container_width=True,
        ):
            st.session_state.interview_question_index = advance_interview_index(question_index, total_questions)
            st.session_state.interview_reference_answer_visible = False
            st.rerun()

    if st.session_state.get("interview_reference_answer_visible", False):
        reference_answer = get_interview_reference_answer(question)
        if reference_answer:
            st.markdown("**Sample answer**")
            st.info(reference_answer)
        else:
            st.warning("A sample answer is not available for this question yet.")

    saved_answer = st.session_state.get("interview_saved_answers", {}).get(question_index, {}).get("answer", "")
    answer = st.text_area("Your Answer", value=saved_answer, height=180, key=f"interview_answer_{question_index}")

    st.markdown(
        """
        <style>
        .stApp .st-key-interview_reply .stButton button,
        .stApp .st-key-interview_save_question .stButton button,
        .stApp .st-key-interview_next_question .stButton button {
            min-height: 2.7rem;
            border-radius: 0.7rem;
            font-weight: 600;
            transition: transform 120ms ease, filter 160ms ease, box-shadow 160ms ease;
        }
        .stApp .st-key-interview_reply .stButton button {
            background: linear-gradient(135deg, #2563eb, #4f46e5) !important;
            border-color: #4f46e5 !important;
        }
        .stApp .st-key-interview_save_question .stButton button {
            background: linear-gradient(135deg, #059669, #0f766e) !important;
            border-color: #0f766e !important;
        }
        .stApp .st-key-interview_next_question .stButton button {
            background: linear-gradient(135deg, #d97706, #ea580c) !important;
            border-color: #ea580c !important;
        }
        .stApp .st-key-interview_reply .stButton button:hover,
        .stApp .st-key-interview_save_question .stButton button:hover,
        .stApp .st-key-interview_next_question .stButton button:hover {
            filter: brightness(1.12);
            box-shadow: 0 5px 14px rgba(37, 99, 235, 0.2);
            transform: translateY(-1px);
        }
        .stApp .st-key-interview_reply .stButton button:active,
        .stApp .st-key-interview_save_question .stButton button:active,
        .stApp .st-key-interview_next_question .stButton button:active {
            transform: scale(0.98);
        }
        @media (max-width: 640px) {
            .stApp .st-key-interview_reply .stButton button,
            .stApp .st-key-interview_save_question .stButton button,
            .stApp .st-key-interview_next_question .stButton button { min-height: 2.5rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Evaluate Answer"):
            if not answer.strip():
                st.warning("Please enter your answer before evaluating.")
                return

            result = save_interview_answer(st.session_state, question_index, role, mode, question, answer)

            st.subheader("Evaluation")
            st.metric("Score", f"{result['score']}/100")
            st.write(result["feedback"])

            st.write("### Strengths")
            for item in result["strengths"]:
                st.markdown(f"- {item}")

            st.write("### Areas to Improve")
            for item in result["weaknesses"]:
                st.markdown(f"- {item}")

            st.write("### Better Answer")
            st.write(result["improved_answer"])

    with col2:
        if st.button("Save Answer & Next Question"):
            if not answer.strip():
                st.warning("Please enter your answer before saving.")
                return

            result = save_interview_answer(st.session_state, question_index, role, mode, question, answer)

            user_id = st.session_state.get("user_id") or 0
            save_interview_session(user_id, role, mode, question, answer, result)

            if question_index < total_questions - 1:
                st.session_state.interview_question_index = advance_interview_index(question_index, total_questions)
                st.session_state.interview_reference_answer_visible = False
                st.success("Answer saved. Moving to the next question.")
                st.rerun()
            else:
                st.success("You finished all questions. Your saved answers are ready to review.")
                st.session_state.interview_question_index = total_questions - 1

    with col3:
        if question_index > 0 and st.button("Previous Question"):
            st.session_state.interview_question_index = max(question_index - 1, 0)
            st.session_state.interview_reference_answer_visible = False
            st.rerun()

    if question_index == total_questions - 1 and question_index > 0:
        st.write("")
        if st.button("Open Saved Interview Feedback"):
            st.session_state.current_page = "saved_interviews"
            st.rerun()
            return


if __name__ == "__main__":
    render_interview_page()
