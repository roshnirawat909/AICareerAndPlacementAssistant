import streamlit as st

from ai.dsa_ai import evaluate_dsa_answer, get_dsa_question, get_dsa_questions, get_dsa_topics
from components.navbar import render_navbar


LANGUAGE_STARTERS = {
    "Python": "def solution(input_data):\n    # TODO: implement the solution\n    pass",
    "JavaScript": "function solution(inputData) {\n  // TODO: implement the solution\n}",
    "TypeScript": "function solution(inputData: unknown): unknown {\n  // TODO: implement the solution\n}",
    "Java": "class Solution {\n    public Object solution(Object inputData) {\n        // TODO: implement the solution\n        return null;\n    }\n}",
    "C++": "class Solution {\npublic:\n    auto solution(/* input */) {\n        // TODO: implement the solution\n    }\n};",
    "C": "void solution(void) {\n    /* TODO: implement the solution */\n}",
    "C#": "public class Solution\n{\n    public object Solve(object inputData)\n    {\n        // TODO: implement the solution\n        return null;\n    }\n}",
    "Go": "func solution(inputData any) any {\n    // TODO: implement the solution\n    return nil\n}",
    "Rust": "fn solution(input_data: /* input type */) -> /* output type */ {\n    // TODO: implement the solution\n}",
    "Kotlin": "class Solution {\n    fun solution(inputData: Any?): Any? {\n        // TODO: implement the solution\n        return null\n    }\n}",
    "Swift": "func solution(_ inputData: Any) -> Any {\n    // TODO: implement the solution\n    return 0\n}",
    "PHP": "<?php\nfunction solution($inputData) {\n    // TODO: implement the solution\n}\n",
    "Ruby": "def solution(input_data)\n  # TODO: implement the solution\nend",
    "Other / Custom": "// Write your solution in any language.\n",
}


def render_dsa_page():
    render_navbar()
    st.title("DSA Practice")
    st.write("Practice selected algorithmic problems with hints, explanations, and solution feedback.")

    topic = st.selectbox("Choose a topic", get_dsa_topics())
    topic_questions = get_dsa_questions(topic)
    question_title = st.selectbox(
        "Choose a question",
        [item["title"] for item in topic_questions],
        key=f"dsa_question_{topic}",
    )
    question = get_dsa_question(topic, question_title)

    st.subheader(question["title"])
    st.write(f"Topic: {question['topic']}")
    st.write(f"Difficulty: {question['difficulty']}")
    st.write(question["problem_statement"])
    st.code(question["example"])
    st.write(f"Constraints: {question['constraints']}")

    with st.expander("Hint"):
        st.write(question["hint"])

    with st.expander("Expected Approach"):
        st.write(question["expected_approach"])

    language = st.selectbox("Programming language", list(LANGUAGE_STARTERS))
    user_code = st.text_area(
        f"Write your solution ({language})",
        height=220,
        value=LANGUAGE_STARTERS[language],
        key=f"dsa_solution_{language}",
    )
    st.caption("Solutions are reviewed with heuristic feedback; code is not compiled or executed.")

    if st.button("Evaluate Solution"):
        result = evaluate_dsa_answer(question, user_code)
        st.metric("Score", f"{result['score']}/100")
        st.write(result["verdict"])
        st.write("### Explanation")
        st.write(result["explanation"])

        with st.expander("View Hint Again"):
            st.write(result["hint"])


if __name__ == "__main__":
    render_dsa_page()
