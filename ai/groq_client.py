import json
import os

from dotenv import load_dotenv
from groq import Groq
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

load_dotenv()

DEFAULT_GROQ_MODELS = [
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
]


def _get_setting(name):
    value = os.getenv(name)
    if value:
        return value

    try:
        return st.secrets.get(name)
    except StreamlitSecretNotFoundError:
        return None


def get_groq_client():
    api_key = _get_setting("GROQ_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here":
        raise ValueError("Missing or invalid GROQ_API_KEY in environment or Streamlit secrets.")
    return Groq(api_key=api_key)


def get_groq_model_candidates():
    configured = (_get_setting("GROQ_MODEL") or "").strip()
    candidates = []
    if configured:
        candidates.append(configured)
    candidates.extend(DEFAULT_GROQ_MODELS)
    return candidates


def safe_json_response(raw_response: str):
    cleaned = raw_response.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    if cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    cleaned = cleaned.strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {"content": cleaned}


def run_groq_prompt(prompt: str, system_prompt: str = "You are a helpful AI assistant."):
    client = get_groq_client()
    last_error = None

    for model_name in get_groq_model_candidates():
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.6,
                max_tokens=800,
            )
            content = response.choices[0].message.content
            if not content:
                return {"error": "Empty response from Groq."}
            return safe_json_response(content)
        except Exception as exc:
            last_error = exc
            continue

    return {"error": f"Groq API error: {str(last_error) if last_error else 'No available model responded.'}"}
