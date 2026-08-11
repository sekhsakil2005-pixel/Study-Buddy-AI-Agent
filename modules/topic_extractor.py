"""
Tool: Extract Topics
Pulls a structured list of topics/subtopics out of the notes so other
tools (quiz, flashcards, planner) can be scoped to a specific topic.
"""
import json
import re
from langchain_core.prompts import ChatPromptTemplate
from modules.llm import get_llm

PROMPT = ChatPromptTemplate.from_template(
    "Analyze these study notes and extract the main topics and their subtopics.\n\n"
    "Return ONLY valid JSON (no markdown fences, no commentary) in this exact shape:\n"
    '{{"topics": [{{"name": "Topic name", "subtopics": ["sub1", "sub2"], '
    '"importance": "high|medium|low"}}]}}\n\n'
    "NOTES:\n{text}\n\nJSON:"
)


def _clean_json(raw: str) -> str:
    # Strip accidental markdown fences if the model adds them
    raw = re.sub(r"^```(json)?", "", raw.strip())
    raw = re.sub(r"```$", "", raw.strip())
    return raw.strip()


def extract_topics(text: str) -> dict:
    llm = get_llm(temperature=0.1)
    resp = llm.invoke(PROMPT.format_messages(text=text[:12000]))
    cleaned = _clean_json(resp.content)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Fallback: return raw text wrapped so UI doesn't crash
        return {"topics": [], "raw_error": cleaned}
