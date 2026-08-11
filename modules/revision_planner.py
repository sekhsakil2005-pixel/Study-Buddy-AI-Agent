"""
Tool: Revision Planner
Builds a day-by-day study schedule across the extracted topics, spaced
by importance and days available, using a simple spaced-repetition-style
distribution (harder/high-importance topics repeat more often).
"""
import json
import re
from langchain_core.prompts import ChatPromptTemplate
from modules.llm import get_llm

PROMPT = ChatPromptTemplate.from_template(
    "Create a {days}-day revision schedule for a student studying these topics:\n"
    "{topics_json}\n\n"
    "The student has about {hours_per_day} hours/day to study. "
    "Prioritize high-importance topics with more sessions and include at least one "
    "cumulative review day near the end. Return ONLY valid JSON, no markdown fences:\n"
    '{{"schedule": [{{"day": 1, "focus_topics": ["..."], '
    '"tasks": ["Read + summarize X", "Flashcards on Y", "Quiz on Z"], '
    '"est_hours": 2}}]}}\n\nJSON:'
)


def _clean_json(raw: str) -> str:
    raw = re.sub(r"^```(json)?", "", raw.strip())
    raw = re.sub(r"```$", "", raw.strip())
    return raw.strip()


def build_plan(topics: list, days: int = 7, hours_per_day: float = 2.0) -> dict:
    llm = get_llm(temperature=0.3)
    resp = llm.invoke(
        PROMPT.format_messages(
            days=days, hours_per_day=hours_per_day, topics_json=json.dumps(topics)
        )
    )
    cleaned = _clean_json(resp.content)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {"schedule": [], "raw_error": cleaned}
