"""
Sahaya — Your AI Companion.
Main entry point for the Sahaya CLI.
"""

import os
import sys
import uuid
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

if not os.environ.get("GROQ_API_KEY"):
    print("Error: GROQ_API_KEY not found in environment. Add it to your .env file.")
    sys.exit(1)

from langgraph.checkpoint.sqlite import SqliteSaver
from sahaya.graph.graph_builder import build_graph
from sahaya.memory.memory_manager import (
    load_user_profile,
    update_user_profile,
    save_episode_summary,
    build_memory_context,
)

DB_PATH = "sahaya_checkpoints.db"
EPISODE_EVERY_N = 5

def _print_welcome():
    print("\n" + "═" * 60)
    print("  Sahaya — Your Personal Guide  ")
    print("═" * 60)
    print("  Hello! I'm Sahaya. I provide direct solutions to your problems.")
    print("  Type 'quit' to end or 'new' for a fresh start.")
    print("═" * 60 + "\n")

def run():
    _print_welcome()

    session_id = str(uuid.uuid4())
    resume = input("  Resume previous session? (Enter ID or press Enter): ").strip()
    if resume:
        session_id = resume
    
    print(f"  Active Session: {session_id[:8]}\n")

    with SqliteSaver.from_conn_string(DB_PATH) as checkpointer:
        graph = build_graph(checkpointer)
        config = {"configurable": {"thread_id": session_id}}
        
        turn_count = 0
        
        print("Sahaya: Hello. I am Sahaya, your personal guide. What can I help you with today?\n")

        while True:
            try:
                user_input = input("You: ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\n\nSahaya: Take care. I'm always here for you. 💙")
                break

            if not user_input: continue
            if user_input.lower() in {"quit", "exit", "bye"}:
                print("\nSahaya: Take care of yourself. Chat soon! 💙")
                break
            
            if user_input.lower() == "new":
                session_id = str(uuid.uuid4())
                turn_count = 0
                config = {"configurable": {"thread_id": session_id}}
                print(f"\n  Starting fresh... (Session: {session_id[:8]})\n")
                print("Sahaya: Fresh start! What's on your mind?\n")
                continue

            turn_count += 1
            
            # Load memory for this turn
            profile = load_user_profile(session_id)
            memory_context = build_memory_context(session_id)

            inputs = {
                "user_message": user_input,
                "session_id": session_id,
                "history": [{"role": "user", "content": user_input}],
                "turn_count": turn_count,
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

            try:
                result = graph.invoke(inputs, config=config)
                response = result.get("final_response") or "I'm here for you. Tell me more?"
                print(f"\nSahaya: {response}\n")
                
                # Update memory: save episode every turn for grounding
                intent = result.get("intent", "chat")
                emotion = result.get("emotion", "")
                summary = f"{user_input[:80]}"
                if emotion and emotion not in ("neutral", "calm", ""):
                    summary += f" [feeling: {emotion}]"
                if intent not in ("greeting", "chat"):
                    summary += f" [topic: {intent}]"
                save_episode_summary(session_id, turn_count, summary)

                # Extract recurring themes and concerns from intent
                existing_profile = load_user_profile(session_id)
                themes = list(existing_profile.get("recurring_themes", []))
                concerns = list(existing_profile.get("previous_concerns", []))

                if intent == "career":
                    theme = "career goals"
                    if theme not in themes:
                        themes.append(theme)
                    concern = user_input[:60]
                    if concern not in concerns:
                        concerns.append(concern)
                elif intent == "academic":
                    theme = "academic stress"
                    if theme not in themes:
                        themes.append(theme)
                    concern = user_input[:60]
                    if concern not in concerns:
                        concerns.append(concern)
                elif intent == "emotional":
                    concern = user_input[:60]
                    if concern not in concerns:
                        concerns.append(concern)

                # Keep lists bounded
                themes = themes[-10:]
                concerns = concerns[-10:]

                update_user_profile(
                    session_id=session_id,
                    recurring_themes=themes,
                    previous_concerns=concerns,
                    therapeutic_style=result.get("therapeutic_style") or existing_profile.get("therapeutic_style"),
                    emotional_pattern=result.get("emotional_patterns") or existing_profile.get("emotional_pattern"),
                    user_preferences=result.get("user_preferences") or existing_profile.get("user_preferences"),
                )
                
            except Exception as e:
                print(f"\nSahaya: I hit a little snag. Could you try that again? ({e})\n")

if __name__ == "__main__":
    run()
