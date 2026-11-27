import re
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:
    from PyPDF2 import PdfReader


def extract_pdf_text(pdf_path: str) -> str:
    if not pdf_path or not Path(pdf_path).exists():
        raise FileNotFoundError("PDF file not found.")

    reader = PdfReader(pdf_path)
    pages = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        pages.append(page_text)
    return "\n".join(pages)


def extract_resume_fields(resume_text: str):
    text = resume_text or ""
    email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    name_match = re.search(r"^\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)", text, re.MULTILINE)

    skills = [
        "Python", "JavaScript", "Java", "C++", "SQL", "MongoDB", "React",
        "Node.js", "HTML", "CSS", "Machine Learning", "AI", "Deep Learning",
        "Pandas", "NumPy", "Data Structures", "Algorithms", "Git", "Docker"
    ]
    detected = [skill for skill in skills if skill.lower() in text.lower()]

    return {
        "name": name_match.group(1) if name_match else "Unknown",
        "email": email_match.group(0) if email_match else "",
        "skills_detected": detected,
    }
