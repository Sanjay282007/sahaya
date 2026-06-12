import streamlit as st
import sys
from pathlib import Path
import uuid
import pandas as pd
import os
from dotenv import load_dotenv
from langgraph.checkpoint.sqlite import SqliteSaver

# Load environment variables
load_dotenv()

# Add project root to sys.path
root_dir = Path(__file__).resolve().parent
if str(root_dir) not in sys.path:
    sys.path.append(str(root_dir))

from sahaya.graph.graph_builder import build_graph
from sahaya.memory.memory_manager import (
    load_user_profile,
    update_user_profile,
    save_episode_summary,
    build_memory_context,
)

# --- Constants ---
DB_PATH = "sahaya_checkpoints.db"

# --- Page Config ---
st.set_page_config(
    page_title="Sahaya | AI Companion",
    page_icon="🌿",
    layout="wide"
)

# --- Custom CSS ---
st.markdown("""
    <style>
    .stApp {
        background-color: #f8f9fa;
    }
    .main .block-container {
        padding-top: 2rem;
    }
    .stChatMessage {
        border-radius: 15px;
        padding: 10px;
        margin-bottom: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# --- Initialization ---
@st.cache_resource
def get_graph():
    # Using a single connection for the whole app session
    checkpointer = SqliteSaver.from_conn_string(DB_PATH)
    return build_graph(checkpointer)

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "turn_count" not in st.session_state:
    st.session_state.turn_count = 0

# --- Sidebar ---
with st.sidebar:
    st.title("🌿 Sahaya")
    st.subheader("Your Supportive Friend")
    
    page = st.radio("Navigation", ["Chat", "Dashboard", "User Profile"])
    
    st.divider()
    if st.button("New Conversation", use_container_width=True):
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.session_state.turn_count = 0
        st.rerun()

    st.divider()
    st.subheader("Session Info")
    st.caption(f"Thread ID: {st.session_state.thread_id[:8]}...")
    
    # Show some quick tips
    st.info("Sahaya is here to listen. You can talk about exams, career, or just how your day went.")

# --- Main Content ---
profile = load_user_profile(st.session_state.thread_id)

if page == "Chat":
    st.title("Conversation")
    
    # Display message history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat Input
    if prompt := st.chat_input("What's on your mind?"):
        # Add user message to UI
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        st.session_state.turn_count += 1
        
        # Prepare inputs for the graph
        memory_context = build_memory_context(st.session_state.thread_id)
        
        inputs = {
            "user_message": prompt,
            "session_id": st.session_state.thread_id,
            "history": [{"role": "user", "content": prompt}],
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

        config = {"configurable": {"thread_id": st.session_state.thread_id}}
        graph = get_graph()

        with st.spinner("Sahaya is thinking..."):
            try:
                result = graph.invoke(inputs, config=config)
                response = result.get("final_response") or "I'm here for you. Tell me more?"
                
                # Update memory
                if st.session_state.turn_count % 5 == 0:
                    summary = f"Turn {st.session_state.turn_count}: {prompt[:50]}..."
                    save_episode_summary(st.session_state.thread_id, st.session_state.turn_count, summary)
                
                update_user_profile(
                    session_id=st.session_state.thread_id,
                    recurring_themes=result.get("recurring_themes", []),
                    previous_concerns=result.get("previous_concerns", []),
                    therapeutic_style=result.get("therapeutic_style"),
                    emotional_pattern=result.get("emotional_patterns"),
                    user_preferences=result.get("user_preferences")
                )
                
            except Exception as e:
                response = f"I hit a little snag: {e}"

        # Add assistant response to UI
        st.session_state.messages.append({"role": "assistant", "content": response})
        with st.chat_message("assistant"):
            st.markdown(response)

elif page == "Dashboard":
    st.title("Emotional Insights")
    
    # In a real app, we'd pull this from the persistent state in the checkpoint or memory DB.
    # For now, let's look at the current profile and recent history.
    
    st.subheader("Your Journey")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("### Recurring Themes")
        themes = profile.get("recurring_themes", [])
        if themes:
            for theme in themes:
                st.success(theme)
        else:
            st.info("No themes identified yet. Keep talking to Sahaya!")

    with col2:
        st.write("### Areas of Concern")
        concerns = profile.get("previous_concerns", [])
        if concerns:
            for concern in concerns:
                st.warning(concern)
        else:
            st.info("No specific concerns recorded.")

    st.divider()
    st.write("### Emotional Patterns")
    pattern = profile.get("emotional_pattern")
    if pattern:
        st.write(pattern)
    else:
        st.write("I'm still learning about your emotional patterns. We'll see more as we talk.")

elif page == "User Profile":
    st.title("User Profile")
    
    st.write("### Sahaya's Notes")
    st.info(f"**Style:** {profile.get('therapeutic_style', 'Supportive Friend')}")
    
    st.divider()
    st.write("### Preferences")
    prefs = profile.get("user_preferences", {})
    if prefs:
        st.json(prefs)
    else:
        st.write("No specific preferences noted yet (e.g., preferred name, topics).")
    
    st.divider()
    if st.button("Export Conversation History"):
        # This is a placeholder for actual export logic
        st.write("Conversation export functionality coming soon!")
