"""
Tool: Summarize
Produces a structured summary (overview + key points) from notes text.
Uses map-reduce so it scales to long documents.
"""
from langchain_core.prompts import ChatPromptTemplate
from modules.llm import get_llm
from modules.pdf_reader import chunk_text

MAP_PROMPT = ChatPromptTemplate.from_template(
    "Summarize the key ideas in this excerpt from a student's study notes. "
    "Be concise, use bullet points, keep technical terms intact.\n\n"
    "EXCERPT:\n{chunk}\n\nSUMMARY:"
)

REDUCE_PROMPT = ChatPromptTemplate.from_template(
    "You are combining partial summaries of one document into a single, "
    "well-organized study summary. Produce:\n"
    "1. A 3-5 sentence overview\n"
    "2. A bulleted list of key points, grouped by sub-topic if possible\n\n"
    "PARTIAL SUMMARIES:\n{partials}\n\nFINAL SUMMARY:"
)


def summarize(text: str, length: str = "medium") -> str:
    """
    length: 'short' | 'medium' | 'detailed' — controls final instruction only;
    map step stays constant so quality doesn't degrade on long docs.
    """
    llm = get_llm(temperature=0.2)
    chunks = chunk_text(text)

    if len(chunks) == 1:
        partials = [chunks[0]]
    else:
        partials = []
        for c in chunks:
            resp = llm.invoke(MAP_PROMPT.format_messages(chunk=c))
            partials.append(resp.content)

    length_hint = {
        "short": "Keep the overview to 2 sentences and key points to at most 6 bullets.",
        "medium": "Use the default level of detail.",
        "detailed": "Be thorough — include sub-bullets for nuance and examples.",
    }.get(length, "")

    combined = "\n\n---\n\n".join(partials)
    resp = llm.invoke(
        REDUCE_PROMPT.format_messages(partials=combined + "\n\n" + length_hint)
    )
    return resp.content
