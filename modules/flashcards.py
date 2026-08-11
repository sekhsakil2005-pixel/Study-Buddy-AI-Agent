"""
Tool: Flashcards
Generates front/back flashcards from notes, optionally scoped to a topic.
"""
import json
import re
from langchain_core.prompts import ChatPromptTemplate
from modules.llm import get_llm

PROMPT = ChatPromptTemplate.from_template(
    "Create {num_cards} flashcards from these study notes{topic_clause}. "
    "Each flashcard should test one atomic fact or concept — keep the front "
    "short (a question or term) and the back concise (1-3 sentences).\n\n"
    "Return ONLY valid JSON, no markdown fences:\n"
    '{{"cards": [{{"front": "...", "back": "..."}}]}}\n\n'
    "NOTES:\n{text}\n\nJSON:"
)


def _clean_json(raw: str) -> str:
    raw = re.sub(r"^```(json)?", "", raw.strip())
    raw = re.sub(r"```$", "", raw.strip())
    return raw.strip()


def generate_flashcards(text: str, num_cards: int = 12, topic: str | None = None) -> dict:
    llm = get_llm(temperature=0.4)
    topic_clause = f", focused specifically on '{topic}'" if topic else ""
    resp = llm.invoke(
        PROMPT.format_messages(num_cards=num_cards, topic_clause=topic_clause, text=text[:12000])
    )
    cleaned = _clean_json(resp.content)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {"cards": [], "raw_error": cleaned}
