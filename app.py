"""
Sahaya — Streamlit Frontend
Run with: streamlit run app.py
"""

import os
import uuid
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── Page config ──────────────────────────────────────────────────
st.set_page_config(
    page_title="Sahaya",
    page_icon="💙",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ───────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Lora:ital,wght@0,400;0,600;1,400&display=swap');

/* Base */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Hide default Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem; padding-bottom: 2rem; max-width: 720px; }

/* ── Header ── */
.sahaya-header {
    text-align: center;
    padding: 2rem 0 1.2rem;
    border-bottom: 1px solid #e8e0f5;
    margin-bottom: 1.5rem;
}
.sahaya-header h1 {
    font-family: 'Lora', serif;
    font-size: 2.2rem;
    font-weight: 600;
    color: #3d2b6b;
    margin: 0;
    letter-spacing: -0.5px;
}
.sahaya-header p {
    font-size: 0.9rem;
    color: #8b7bb0;
    margin: 0.3rem 0 0;
    font-style: italic;
}

/* ── Chat bubbles ── */
.chat-row {
    display: flex;
    margin-bottom: 1rem;
    align-items: flex-end;
    gap: 0.5rem;
}
.chat-row.user { flex-direction: row-reverse; }

.avatar {
    width: 32px; height: 32px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
}
.avatar.sahaya { background: #ede8f8; }
.avatar.user   { background: #e8f0fe; }

.bubble {
    max-width: 78%;
    padding: 0.75rem 1rem;
    border-radius: 18px;
    line-height: 1.6;
    font-size: 0.93rem;
}
.bubble.sahaya {
    background: #f5f2fc;
    color: #2d1f5e;
    border-bottom-left-radius: 4px;
    border: 1px solid #e6dff5;
}
.bubble.user {
    background: #4a3580;
    color: #fff;
    border-bottom-right-radius: 4px;
}

/* ── Typing indicator ── */
.typing {
    display: flex; align-items: center; gap: 4px;
    padding: 0.6rem 0.9rem;
    background: #f5f2fc;
    border-radius: 18px;
    border-bottom-left-radius: 4px;
    border: 1px solid #e6dff5;
    width: fit-content;
}
.typing span {
    width: 6px; height: 6px;
    background: #9b8ec4;
    border-radius: 50%;
    display: inline-block;
    animation: bounce 1.2s infinite;
}
.typing span:nth-child(2) { animation-delay: 0.2s; }
.typing span:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce {
    0%, 60%, 100% { transform: translateY(0); }
    30% { transform: translateY(-5px); }
}

/* ── Input area ── */
.stTextInput > div > div > input {
    border-radius: 24px !important;
    border: 1.5px solid #d0c5f0 !important;
    padding: 0.65rem 1.1rem !important;
    font-size: 0.93rem !important;
    background: #faf9fe !important;
    color: #2d1f5e !important;
    box-shadow: none !important;
    transition: border 0.2s;
}
.stTextInput > div > div > input:focus {
    border-color: #7c5cbf !important;
    outline: none !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #f0ecfb;
    border-right: 1px solid #e0d8f5;
}
[data-testid="stSidebar"] .stMarkdown h3 {
    color: #3d2b6b;
    font-family: 'Lora', serif;
    font-size: 1rem;
}

/* Session badge */
.session-badge {
    background: #ede8f8;
    border-radius: 8px;
    padding: 0.5rem 0.75rem;
    font-size: 0.78rem;
    color: #5c3fa0;
    font-family: monospace;
    margin-bottom: 0.5rem;
    word-break: break-all;
}

/* Memory pills */
.memory-pill {
    display: inline-block;
    background: #e8e0f8;
    border-radius: 20px;
    padding: 0.2rem 0.6rem;
    font-size: 0.74rem;
    color: #4a3580;
    margin: 0.15rem 0.1rem;
}

/* Intent badge */
.intent-badge {
    font-size: 0.72rem;
    padding: 0.15rem 0.5rem;
    border-radius: 10px;
    margin-left: 0.4rem;
    font-weight: 500;
    vertical-align: middle;
}
.intent-greeting  { background: #d4f5e0; color: #1a6640; }
.intent-knowledge { background: #dce8ff; color: #1a3a80; }
.intent-emotional { background: #ffe8e8; color: #80241a; }
.intent-academic  { background: #fff3d4; color: #7a5200; }
.intent-career    { background: #e8f5ff; color: #1a4d80; }
.intent-crisis    { background: #ffe0e0; color: #a00000; }
.intent-chat      { background: #f0f0f0; color: #444; }

/* Scrollable chat area */
.chat-area {
    min-height: 420px;
    max-height: 520px;
    overflow-y: auto;
    padding: 0.5rem 0.25rem;
    margin-bottom: 1rem;
}

/* Button */
.stButton button {
    border-radius: 20px !important;
    border: 1.5px solid #d0c5f0 !important;
    background: white !important;
    color: #4a3580 !important;
    font-size: 0.82rem !important;
    padding: 0.3rem 1rem !important;
    transition: all 0.2s !important;
}
.stButton button:hover {
    background: #f0ecfb !important;
    border-color: #7c5cbf !important;
}
</style>
""", unsafe_allow_html=True)


# ── Session state init ───────────────────────────────────────────
def _init_state():
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "turn_count" not in st.session_state:
        st.session_state.turn_count = 0
    if "graph" not in st.session_state:
        st.session_state.graph = None
    if "checkpointer_ctx" not in st.session_state:
        st.session_state.checkpointer_ctx = None
    if "graph_config" not in st.session_state:
        st.session_state.graph_config = None
    if "sahaya_greeted" not in st.session_state:
        st.session_state.sahaya_greeted = False

_init_state()


# ── Graph init ───────────────────────────────────────────────────
@st.cache_resource
def _get_checkpointer():
    from langgraph.checkpoint.sqlite import SqliteSaver
    return SqliteSaver.from_conn_string("sahaya_checkpoints.db")

def _ensure_graph():
    if st.session_state.graph is None:
        from sahaya.graph.graph_builder import build_graph
        checkpointer = _get_checkpointer().__enter__()
        st.session_state.graph = build_graph(checkpointer)
        st.session_state.graph_config = {
            "configurable": {"thread_id": st.session_state.session_id}
        }

_ensure_graph()


# ── Sahaya invoke ────────────────────────────────────────────────
def send_to_sahaya(user_input: str) -> dict:
    from sahaya.memory.memory_manager import (
        load_user_profile, update_user_profile,
        save_episode_summary, build_memory_context,
    )

    st.session_state.turn_count += 1
    session_id = st.session_state.session_id

    profile = load_user_profile(session_id)
    memory_context = build_memory_context(session_id)

    inputs = {
        "user_message": user_input,
        "session_id": session_id,
        "history": [{"role": "user", "content": user_input}],
        "turn_count": st.session_state.turn_count,
        "memory_context": memory_context,
        "user_preferences": profile.get("user_preferences", {}),
        "recurring_themes": profile.get("recurring_themes", []),
        "previous_concerns": profile.get("previous_concerns", []),
        "emotional_patterns": profile.get("emotional_pattern", ""),
        "therapeutic_style": profile.get("therapeutic_style", "supportive"),
        "clarification_needed": False,
        "clarification_answered": False,
        "emotion_history": [],
    }

    result = st.session_state.graph.invoke(inputs, config=st.session_state.graph_config)
    response = result.get("final_response") or "I'm here for you. Tell me more?"

    # Update memory
    intent = result.get("intent", "chat") or "chat"
    emotion = result.get("emotion", "") or ""
    summary = user_input[:80]
    if emotion and emotion not in ("neutral", "calm", ""):
        summary += f" [feeling: {emotion}]"
    if intent not in ("greeting", "chat"):
        summary += f" [topic: {intent}]"
    save_episode_summary(session_id, st.session_state.turn_count, summary)

    existing = load_user_profile(session_id)
    themes = list(existing.get("recurring_themes", []))
    concerns = list(existing.get("previous_concerns", []))
    if intent == "career":
        if "career goals" not in themes: themes.append("career goals")
        if user_input[:60] not in concerns: concerns.append(user_input[:60])
    elif intent == "academic":
        if "academic stress" not in themes: themes.append("academic stress")
        if user_input[:60] not in concerns: concerns.append(user_input[:60])
    elif intent == "emotional":
        if user_input[:60] not in concerns: concerns.append(user_input[:60])

    update_user_profile(
        session_id=session_id,
        recurring_themes=themes[-10:],
        previous_concerns=concerns[-10:],
        therapeutic_style=result.get("therapeutic_style") or existing.get("therapeutic_style"),
        emotional_pattern=result.get("emotional_patterns") or existing.get("emotional_pattern"),
        user_preferences=result.get("user_preferences") or existing.get("user_preferences"),
    )

    return {"response": response, "intent": intent, "emotion": emotion}


# ── Render helpers ───────────────────────────────────────────────
INTENT_LABELS = {
    "greeting": "👋 greeting",
    "chat": "💬 chat",
    "general_knowledge": "📚 knowledge",
    "emotional": "💜 emotional",
    "academic": "📖 academic",
    "career": "💼 career",
    "safety": "🛡 safety",
    "crisis": "🆘 crisis",
}

def _intent_badge(intent: str) -> str:
    label = INTENT_LABELS.get(intent, intent)
    css_class = f"intent-{intent.replace('general_knowledge','knowledge')}"
    return f'<span class="intent-badge {css_class}">{label}</span>'

def _render_messages():
    html = '<div class="chat-area" id="chat-area">'
    for msg in st.session_state.messages:
        role = msg["role"]
        content = msg["content"]
        intent = msg.get("intent", "")

        if role == "assistant":
            badge = _intent_badge(intent) if intent else ""
            html += f"""
            <div class="chat-row">
              <div class="avatar sahaya">💙</div>
              <div>
                <div class="bubble sahaya">{content}</div>
                {badge}
              </div>
            </div>"""
        else:
            html += f"""
            <div class="chat-row user">
              <div class="avatar user">🧑</div>
              <div class="bubble user">{content}</div>
            </div>"""

    html += "</div>"
    # Auto-scroll to bottom
    html += """
    <script>
      const area = document.getElementById('chat-area');
      if (area) area.scrollTop = area.scrollHeight;
    </script>"""
    return html


# ── Sidebar ──────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 💙 Sahaya")
    st.markdown("*Your supportive AI friend*")
    st.divider()

    st.markdown("**Session**")
    sid = st.session_state.session_id
    st.markdown(f'<div class="session-badge">{sid}</div>', unsafe_allow_html=True)

    st.text_input(
        "Resume session ID",
        key="resume_input",
        placeholder="Paste a session ID...",
        label_visibility="collapsed",
    )
    if st.button("↩ Resume", use_container_width=True):
        resume_id = st.session_state.resume_input.strip()
        if resume_id:
            st.session_state.session_id = resume_id
            st.session_state.messages = []
            st.session_state.turn_count = 0
            st.session_state.sahaya_greeted = False
            st.session_state.graph_config = {"configurable": {"thread_id": resume_id}}
            st.rerun()

    if st.button("✨ New session", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.session_state.turn_count = 0
        st.session_state.sahaya_greeted = False
        st.session_state.graph_config = {"configurable": {"thread_id": st.session_state.session_id}}
        st.rerun()

    st.divider()

    # Memory panel
    from sahaya.memory.memory_manager import load_user_profile, get_recent_episodes
    profile = load_user_profile(st.session_state.session_id)
    themes = profile.get("recurring_themes", [])
    concerns = profile.get("previous_concerns", [])
    episodes = get_recent_episodes(st.session_state.session_id, limit=3)

    st.markdown("**Memory**")
    if themes:
        st.markdown("Themes:")
        pills = " ".join(f'<span class="memory-pill">{t}</span>' for t in themes[-5:])
        st.markdown(pills, unsafe_allow_html=True)
    if concerns:
        st.markdown("Recent concerns:")
        for c in concerns[-3:]:
            st.markdown(f"<small>• {c[:50]}{'…' if len(c)>50 else ''}</small>", unsafe_allow_html=True)
    if episodes:
        st.markdown("Past turns:")
        for e in episodes:
            st.markdown(f"<small>• {e[:55]}{'…' if len(e)>55 else ''}</small>", unsafe_allow_html=True)
    if not themes and not concerns:
        st.markdown("<small style='color:#9b8ec4'>No memory yet — start chatting!</small>", unsafe_allow_html=True)


# ── Main UI ──────────────────────────────────────────────────────
st.markdown("""
<div class="sahaya-header">
  <h1>Sahaya</h1>
  <p>Your Personal Guide.</p>
</div>
""", unsafe_allow_html=True)

# First greeting
if not st.session_state.sahaya_greeted:
    st.session_state.messages.append({
        "role": "assistant",
        "content": "Hello. I am Sahaya, your personal guide. What problem can I help you resolve today?",
        "intent": "greeting",
    })
    st.session_state.sahaya_greeted = True

# Render chat
st.markdown(_render_messages(), unsafe_allow_html=True)

# Input form
with st.form(key="chat_form", clear_on_submit=True):
    col1, col2 = st.columns([6, 1])
    with col1:
        user_input = st.text_input(
            "Message",
            placeholder="Say something...",
            label_visibility="collapsed",
        )
    with col2:
        submitted = st.form_submit_button("Send")

if submitted and user_input.strip():
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input.strip()})

    # Show spinner while Sahaya thinks
    with st.spinner(""):
        try:
            result = send_to_sahaya(user_input.strip())
            st.session_state.messages.append({
                "role": "assistant",
                "content": result["response"],
                "intent": result["intent"],
            })
        except Exception as e:
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"I hit a little snag — could you try again? ({e})",
                "intent": "chat",
            })

    st.rerun()
