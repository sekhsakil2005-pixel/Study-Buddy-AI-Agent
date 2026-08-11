"""
Tool: Generate Quiz
Creates MCQ + short-answer questions at a chosen difficulty, scoped
optionally to one topic. Returns structured JSON for the Streamlit UI.
"""
import json
import re
from langchain_core.prompts import ChatPromptTemplate
from modules.llm import get_llm

PROMPT = ChatPromptTemplate.from_template(
    "You are a quiz-writing tutor. Based on the notes below, write {num_questions} "
    "quiz questions at {difficulty} difficulty{topic_clause}.\n"
    "Mix question types: about 60% multiple-choice (4 options), 40% short-answer.\n\n"
    "Return ONLY valid JSON, no markdown fences, in this exact shape:\n"
    '{{"questions": [\n'
    '  {{"type": "mcq", "question": "...", "options": ["A","B","C","D"], '
    '"answer": "A", "explanation": "..."}},\n'
    '  {{"type": "short", "question": "...", "answer": "model answer text", '
    '"explanation": "..."}}\n'
    "]}}\n\n"
    "NOTES:\n{text}\n\nJSON:"
)


def _clean_json(raw: str) -> str:
    raw = re.sub(r"^```(json)?", "", raw.strip())
    raw = re.sub(r"```$", "", raw.strip())
    return raw.strip()


def generate_quiz(text: str, num_questions: int = 8, difficulty: str = "medium",
                   topic: str | None = None) -> dict:
    llm = get_llm(temperature=0.6)
    topic_clause = f", focused specifically on the topic '{topic}'" if topic else ""
    resp = llm.invoke(
        PROMPT.format_messages(
            num_questions=num_questions,
            difficulty=difficulty,
            topic_clause=topic_clause,
            text=text[:12000],
        )
    )
    cleaned = _clean_json(resp.content)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {"questions": [], "raw_error": cleaned}
