import plotly.express as px


def skill_progress_chart():
    df = {
        "Skill": ["Web Dev", "Python", "DSA", "AI/ML", "Communication"],
        "Progress": [78, 88, 64, 72, 81],
    }
    return px.bar(df, x="Skill", y="Progress", color="Skill", title="Skill Progress")


def learning_progress_chart():
    weeks = ["W1", "W2", "W3", "W4", "W5", "W6", "W7", "W8"]
    progress = [20, 35, 46, 58, 67, 76, 82, 90]
    return px.line(x=weeks, y=progress, markers=True, title="Learning Progress")


def interview_performance_chart():
    categories = ["HR", "Technical", "Project", "DSA", "Confidence"]
    scores = [74, 81, 72, 66, 85]
    return px.bar(x=categories, y=scores, title="Interview Performance")


def dsa_performance_chart():
    topics = ["Arrays", "Strings", "Graphs", "DP", "Trees"]
    accuracy = [80, 76, 68, 60, 70]
    return px.area(x=topics, y=accuracy, title="DSA Performance")
