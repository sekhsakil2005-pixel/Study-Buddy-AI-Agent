"""
Tool: Evaluate Answers
Grades short-answer responses against the model answer (MCQs are graded
by exact match in the UI layer, this handles the free-text ones) and
gives constructive feedback.
"""
import json
import re
from langchain_core.prompts import ChatPromptTemplate
from modules.llm import get_llm

PROMPT = ChatPromptTemplate.from_template(
    "You are grading a student's short-answer response.\n\n"
    "Question: {question}\n"
    "Model answer: {model_answer}\n"
    "Student's answer: {student_answer}\n\n"
    "Judge the student's answer on correctness and completeness, not exact wording. "
    "Return ONLY valid JSON, no markdown fences:\n"
    '{{"score": 0-100, "verdict": "correct|partially_correct|incorrect", '
    '"feedback": "2-3 sentences of constructive feedback"}}\n\nJSON:'
)


def _clean_json(raw: str) -> str:
    raw = re.sub(r"^```(json)?", "", raw.strip())
    raw = re.sub(r"```$", "", raw.strip())
    return raw.strip()


def evaluate_answer(question: str, model_answer: str, student_answer: str) -> dict:
    llm = get_llm(temperature=0.0)
    resp = llm.invoke(
        PROMPT.format_messages(
            question=question, model_answer=model_answer, student_answer=student_answer
        )
    )
    cleaned = _clean_json(resp.content)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {"score": 0, "verdict": "incorrect", "feedback": cleaned}
