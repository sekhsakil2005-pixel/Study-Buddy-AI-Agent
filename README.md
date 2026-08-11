# Study Buddy AI Agent

An AI study agent that learns from your uploaded notes/PDFs and helps you
summarize, quiz, drill flashcards, and plan revision — built with
Python + LangChain + Streamlit.

## Features → Tool mapping

| Required tool        | Module                            |
|-----------------------|------------------------------------|
| Read PDF              | `modules/pdf_reader.py`            |
| Summarize             | `modules/summarizer.py`            |
| Extract topics        | `modules/topic_extractor.py`       |
| Generate quiz         | `modules/quiz_generator.py`        |
| Evaluate answers       | `modules/evaluator.py`             |
| Flashcards            | `modules/flashcards.py`            |
| Revision planner       | `modules/revision_planner.py`      |
| Explain concepts       | `modules/concept_explainer.py`     |

Bonus features included:
- **Difficulty levels** — quiz difficulty (easy/medium/hard) and concept
  explanations (beginner/intermediate/advanced).
- **Study schedule** — the Revision Planner tab builds a day-by-day plan
  weighted by topic importance and your available hours/day.
- **Voice mode (read-aloud)** — a "🔊 Read aloud" button uses the browser's
  built-in speech synthesis to read summaries/explanations aloud, no extra
  API key needed. (Voice *input*/transcription isn't wired up — see Notes
  below if you want to add it.)

## Setup

```bash
cd study_buddy
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # then add your ANTHROPIC_API_KEY
streamlit run app.py
```

The app opens at `http://localhost:8501`.

## How it works

1. **Upload** a PDF/TXT/MD file in the sidebar → `pdf_reader.py` extracts
   and chunks the text (pdfplumber + LangChain's text splitter).
2. **Summarize** uses a map-reduce pattern: each chunk is summarized, then
   the partial summaries are combined into one structured overview.
3. **Extract Topics** asks the model for structured JSON (topic name,
   subtopics, importance) so the Quiz, Flashcards, and Planner tabs can
   scope themselves to a specific topic.
4. **Generate Quiz** creates a mix of MCQ + short-answer questions as JSON;
   MCQs are graded instantly client-side, short answers are graded by
   `evaluator.py` which compares meaning (not exact wording) against a
   model answer and returns a 0–100 score + feedback.
5. **Flashcards** are simple front/back JSON cards rendered as a flippable
   grid.
6. **Revision Planner** takes the extracted topics + how many days/hours
   you have and produces a day-by-day schedule, front-loading
   high-importance topics and adding a cumulative review day near the end.
7. **Explain a Concept** is free-form Q&A grounded in your notes, adjustable
   to a difficulty level.

## Notes / extending further

- **Swap LLM provider:** everything routes through `modules/llm.py` —
  change that one file (e.g. to `ChatOpenAI`) to switch providers.
- **Add real voice input:** wire `st.audio_input` (Streamlit ≥1.38) to a
  speech-to-text service (e.g. Whisper) and feed the transcript into the
  short-answer quiz field or the concept-explainer text box.
- **Persistence:** currently everything lives in `st.session_state` (resets
  on refresh). For multi-session use, add a small SQLite layer to save
  notes/quiz history/flashcard decks per user.
- **Spaced repetition:** the planner currently does a single pass; for true
  spaced repetition, track per-card/topic correctness over time and feed
  that history back into `revision_planner.py`'s prompt.
