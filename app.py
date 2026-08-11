"""
Study Buddy AI Agent — Streamlit app
Ties together: Read PDF, Summarize, Extract Topics, Generate Quiz,
Evaluate Answers, Flashcards, Revision Planner, Explain Concepts.
Bonus: difficulty levels, study schedule, voice mode (read-aloud).
"""
import streamlit as st
import streamlit.components.v1 as components

from modules.pdf_reader import extract_text_from_upload
from modules.summarizer import summarize
from modules.topic_extractor import extract_topics
from modules.quiz_generator import generate_quiz
from modules.evaluator import evaluate_answer
from modules.flashcards import generate_flashcards
from modules.revision_planner import build_plan
from modules.concept_explainer import explain_concept

st.set_page_config(page_title="Study Buddy AI", page_icon="📚", layout="wide")

st.markdown("""
<style>

/* ---------- Background ---------- */
.stApp{
    background: linear-gradient(135deg,#0F172A,#1E3A8A,#2563EB);
    background-size:400% 400%;
}

/* ---------- Main Container ---------- */
.block-container{
    background:rgba(255,255,255,.92);
    padding:35px;
    border-radius:20px;
    box-shadow:0 15px 40px rgba(0,0,0,.20);
    margin-top:20px;
    margin-bottom:20px;
}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"]{
    background:#111827;
}

section[data-testid="stSidebar"] *{
    color:white !important;
}

/* Upload Box */
[data-testid="stFileUploader"]{
    background:#1E293B !important;
    border:2px dashed #3B82F6;
    border-radius:15px;
    padding:18px;
    color:white !important;
}

/* Upload button */
[data-testid="stFileUploader"] button{
    background:#2563EB !important;
    color:white !important;
    border-radius:10px;
    border:none;
}

/* Upload text */
[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] span{
    color:white !important;
}

/* ---------- Tabs ---------- */
button[data-baseweb="tab"]{
    border-radius:12px !important;
    background:#F3F4F6 !important;
    margin-right:10px;
    font-weight:600;
}

button[data-baseweb="tab"][aria-selected="true"]{
    background:#2563EB !important;
    color:white !important;
}

/* ---------- Buttons ---------- */
.stButton>button{
    background:linear-gradient(90deg,#2563EB,#3B82F6);
    color:white;
    border:none;
    border-radius:12px;
    padding:12px 28px;
    font-weight:bold;
}

.stButton>button:hover{
    transform:scale(1.05);
    transition:.3s;
}

/* ---------- Headers ---------- */
h1{
    color:#2563EB !important;
    font-size:52px !important;
    font-weight:800 !important;
}

h2{
    color:#1E40AF !important;
}

hr{
    border:1px solid #E5E7EB;
}

/* ---------- Radio ---------- */
.stRadio label{
    font-size:17px;
}

/* ---------- Scroll ---------- */
::-webkit-scrollbar{
    width:8px;
}

::-webkit-scrollbar-thumb{
    background:#2563EB;
    border-radius:10px;
}

</style>
""", unsafe_allow_html=True)
# Header
st.markdown("""
<h1 style="text-align:center;color:#2563EB;">
📚 Study Buddy AI Agent
</h1>

<p style="text-align:center;font-size:18px;color:gray;">
Summarize • Quiz • Flashcards • Revision Planner • AI Concept Explainer
</p>

<hr>
""", unsafe_allow_html=True)


# ---------- session state ----------
for key, default in {
    "notes_text": "",
    "summary": "",
    "topics": None,
    "quiz": None,
    "flashcards": None,
    "plan": None,
    "flip_states": {},
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def speak_button(text: str, key: str):
    """Bonus: voice mode — reads text aloud using the browser's built-in
    speech synthesis (no external API/key needed)."""
    safe_text = text.replace("`", "'").replace("\\", "").replace("\n", " ")
    components.html(
        f"""
        <button onclick="
            const u = new SpeechSynthesisUtterance(`{safe_text}`);
            window.speechSynthesis.cancel();
            window.speechSynthesis.speak(u);
        " style="padding:6px 14px;border-radius:6px;border:1px solid #ccc;
                  background:#f5f5f5;cursor:pointer;">🔊 Read aloud</button>
        """,
        height=45,
    )


# ---------- sidebar: upload ----------
st.sidebar.title("📚 Study Buddy")
uploaded = st.sidebar.file_uploader(
    "Upload notes (PDF, TXT, or MD)", type=["pdf", "txt", "md"]
)

if uploaded is not None:
    if st.sidebar.button("📖 Load notes", use_container_width=True):
        with st.spinner("Reading file..."):
            st.session_state.notes_text = extract_text_from_upload(uploaded)
            # reset downstream state when new notes load
            st.session_state.summary = ""
            st.session_state.topics = None
            st.session_state.quiz = None
            st.session_state.flashcards = None
            st.session_state.plan = None
        st.sidebar.success(f"Loaded {len(st.session_state.notes_text)} characters.")

if st.session_state.notes_text:
    st.sidebar.caption(f"Notes loaded: {len(st.session_state.notes_text)} chars")
else:
    st.sidebar.info("Upload a file to get started.")

# ---------- main tabs ----------
tabs = st.tabs(
    ["Summary", "Topics", "Quiz", "Flashcards", "Revision Planner", "Explain a Concept"]
)

# --- Summary ---
with tabs[0]:
    st.header("Summarize")
    length = st.radio("Length", ["short", "medium", "detailed"], horizontal=True)
    if st.button("Generate summary", disabled=not st.session_state.notes_text):
        with st.spinner("Summarizing..."):
            st.session_state.summary = summarize(st.session_state.notes_text, length)
    if st.session_state.summary:
        st.markdown(st.session_state.summary)
        speak_button(st.session_state.summary, "summary")

# --- Topics ---
with tabs[1]:
    st.header("Extract Topics")
    if st.button("Extract topics", disabled=not st.session_state.notes_text):
        with st.spinner("Analyzing structure..."):
            st.session_state.topics = extract_topics(st.session_state.notes_text)
    if st.session_state.topics and st.session_state.topics.get("topics"):
        for t in st.session_state.topics["topics"]:
            with st.expander(f"**{t['name']}**  ·  importance: {t.get('importance','—')}"):
                for sub in t.get("subtopics", []):
                    st.markdown(f"- {sub}")

# --- Quiz ---
with tabs[2]:
    st.header("Generate & Take a Quiz")
    col1, col2, col3 = st.columns(3)
    with col1:
        num_q = st.slider("Number of questions", 3, 15, 8)
    with col2:
        difficulty = st.selectbox("Difficulty", ["easy", "medium", "hard"], index=1)
    with col3:
        topic_names = [t["name"] for t in (st.session_state.topics or {}).get("topics", [])]
        topic_choice = st.selectbox("Scope to topic (optional)", ["All topics"] + topic_names)

    if st.button("Generate quiz", disabled=not st.session_state.notes_text):
        with st.spinner("Writing questions..."):
            scope = None if topic_choice == "All topics" else topic_choice
            st.session_state.quiz = generate_quiz(
                st.session_state.notes_text, num_q, difficulty, scope
            )

    if st.session_state.quiz and st.session_state.quiz.get("questions"):
        with st.form("quiz_form"):
            responses = {}
            for i, q in enumerate(st.session_state.quiz["questions"]):
                st.markdown(f"**Q{i+1}. {q['question']}**")
                if q["type"] == "mcq":
                    responses[i] = st.radio(
                        "Choose one:", q["options"], key=f"mcq_{i}", label_visibility="collapsed"
                    )
                else:
                    responses[i] = st.text_area(
                        "Your answer:", key=f"short_{i}", label_visibility="collapsed"
                    )
                st.divider()
            submitted = st.form_submit_button("Submit quiz")

        if submitted:
            score_total, score_max = 0, 0
            for i, q in enumerate(st.session_state.quiz["questions"]):
                score_max += 100
                if q["type"] == "mcq":
                    correct = responses[i].strip().startswith(q["answer"].strip()[0]) or \
                               responses[i].strip() == q["answer"].strip()
                    pts = 100 if correct else 0
                    score_total += pts
                    verdict = "✅ Correct" if correct else f"❌ Correct answer: {q['answer']}"
                    st.markdown(f"**Q{i+1}:** {verdict}")
                else:
                    with st.spinner(f"Grading Q{i+1}..."):
                        result = evaluate_answer(q["question"], q["answer"], responses[i])
                    score_total += result.get("score", 0)
                    st.markdown(
                        f"**Q{i+1}:** {result.get('verdict','—')} "
                        f"({result.get('score',0)}/100) — {result.get('feedback','')}"
                    )
            st.success(f"Overall score: {round(score_total/max(score_max,1)*100)}%")

# --- Flashcards ---
with tabs[3]:
    st.header("Flashcards")
    num_cards = st.slider("Number of cards", 4, 30, 12)
    topic_names_fc = [t["name"] for t in (st.session_state.topics or {}).get("topics", [])]
    topic_choice_fc = st.selectbox(
        "Scope to topic (optional)", ["All topics"] + topic_names_fc, key="fc_topic"
    )
    if st.button("Generate flashcards", disabled=not st.session_state.notes_text):
        with st.spinner("Building flashcards..."):
            scope = None if topic_choice_fc == "All topics" else topic_choice_fc
            st.session_state.flashcards = generate_flashcards(
                st.session_state.notes_text, num_cards, scope
            )

    if st.session_state.flashcards and st.session_state.flashcards.get("cards"):
        cols = st.columns(3)
        for i, card in enumerate(st.session_state.flashcards["cards"]):
            col = cols[i % 3]
            flip_key = f"flip_{i}"
            if flip_key not in st.session_state.flip_states:
                st.session_state.flip_states[flip_key] = False
            with col:
                side = "Back" if st.session_state.flip_states[flip_key] else "Front"
                content = card["back"] if st.session_state.flip_states[flip_key] else card["front"]
                st.markdown(
                    f"<div style='border:1px solid #ddd;border-radius:10px;padding:16px;"
                    f"min-height:110px;margin-bottom:6px;'><small>{side}</small><br>"
                    f"<b>{content}</b></div>",
                    unsafe_allow_html=True,
                )
                if st.button("Flip", key=f"btn_{flip_key}"):
                    st.session_state.flip_states[flip_key] = not st.session_state.flip_states[flip_key]

# --- Revision Planner ---
with tabs[4]:
    st.header("Revision Planner")
    colA, colB = st.columns(2)
    with colA:
        days = st.slider("Days until exam", 1, 30, 7)
    with colB:
        hours = st.slider("Study hours per day", 0.5, 8.0, 2.0, step=0.5)

    can_plan = bool(st.session_state.topics and st.session_state.topics.get("topics"))
    if not can_plan:
        st.info("Extract topics first (in the Topics tab) to build a plan.")
    if st.button("Build revision plan", disabled=not can_plan):
        with st.spinner("Scheduling your revision..."):
            st.session_state.plan = build_plan(
                st.session_state.topics["topics"], days, hours
            )

    if st.session_state.plan and st.session_state.plan.get("schedule"):
        for day in st.session_state.plan["schedule"]:
            with st.expander(f"Day {day['day']} — {', '.join(day['focus_topics'])} (~{day['est_hours']}h)"):
                for task in day["tasks"]:
                    st.checkbox(task, key=f"task_{day['day']}_{task[:20]}")

# --- Explain a Concept ---
with tabs[5]:
    st.header("Explain a Concept")
    level = st.select_slider(
        "Difficulty level", options=["beginner", "intermediate", "advanced"], value="intermediate"
    )
    concept = st.text_input("What do you want explained?")
    if st.button("Explain", disabled=not concept):
        with st.spinner("Thinking..."):
            explanation = explain_concept(concept, st.session_state.notes_text, level)
        st.markdown(explanation)
        speak_button(explanation, "explain")
