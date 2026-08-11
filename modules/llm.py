"""
Central LLM factory so every module shares one configured client.
Swap the provider here (e.g. to ChatOpenAI) without touching other modules.
"""
import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic

load_dotenv()

_MODEL_NAME = os.getenv("MODEL_NAME", "claude-sonnet-4-6")
_API_KEY = os.getenv("ANTHROPIC_API_KEY")


def get_llm(temperature: float = 0.3):
    """Return a configured chat model instance.

    temperature is exposed per-call because some tools (quiz generation,
    flashcards) benefit from more variety than others (summaries, evaluation).
    """
    if not _API_KEY:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key."
        )
    return ChatAnthropic(
        model=_MODEL_NAME,
        temperature=temperature,
        anthropic_api_key=_API_KEY,
        max_tokens=4096,
    )
