"""
Tool: Explain Concepts
Free-form Q&A grounded in the uploaded notes, adjustable to the
student's chosen difficulty/depth level (bonus feature).
"""
from langchain_core.prompts import ChatPromptTemplate
from modules.llm import get_llm

PROMPT = ChatPromptTemplate.from_template(
    "You are a patient tutor. Using the study notes as context (and general "
    "knowledge if the notes don't fully cover it), explain the following concept "
    "at a {level} level.\n\n"
    "Levels: 'beginner' = simple language, analogies, no jargon. "
    "'intermediate' = standard textbook explanation with correct terminology. "
    "'advanced' = rigorous, assumes strong background, dives into nuance/edge cases.\n\n"
    "NOTES CONTEXT:\n{context}\n\n"
    "CONCEPT TO EXPLAIN: {concept}\n\nEXPLANATION:"
)


def explain_concept(concept: str, context: str, level: str = "intermediate") -> str:
    llm = get_llm(temperature=0.3)
    resp = llm.invoke(
        PROMPT.format_messages(level=level, context=context[:8000], concept=concept)
    )
    return resp.content
