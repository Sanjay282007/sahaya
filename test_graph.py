import os
import sys
from dotenv import load_dotenv
import uuid

load_dotenv()

from sahaya.graph.graph_builder import build_graph
from langgraph.checkpoint.sqlite import SqliteSaver

def test_run():
    session_id = str(uuid.uuid4())
    with SqliteSaver.from_conn_string(":memory:") as checkpointer:
        graph = build_graph(checkpointer)
        config = {"configurable": {"thread_id": session_id}}
        
        inputs = {
            "user_message": "Hi, I'm feeling a bit stressed about my exams.",
            "session_id": session_id,
            "history": [],
            "turn_count": 1,
            "memory_context": "New conversation.",
            "user_preferences": {},
            "recurring_themes": [],
            "previous_concerns": [],
            "emotional_patterns": "",
            "therapeutic_style": "supportive",
            "clarification_needed": False,
            "clarification_answered": False,
            "emotion_history": [],
        }

        try:
            print("Invoking graph...")
            result = graph.invoke(inputs, config=config)
            print("\nResponse:", result.get("final_response"))
            print("\nIntent:", result.get("intent"))
            print("Emotion:", result.get("emotion"))
            print("Risk Level:", result.get("risk_level"))
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_run()
