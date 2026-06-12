import os
import uuid
from langgraph.checkpoint.sqlite import SqliteSaver
from sahaya.graph.graph_builder import build_graph
from sahaya.memory.memory_manager import load_user_profile, build_memory_context

TEST_INPUTS = {
    "Greetings": ["hi", "hello", "hey", "good morning"],
    "General": ["how are you", "who are you", "what can you do"],
    "Knowledge": ["what is AI", "explain Python", "what is machine learning"],
    "Academic": ["I failed my exam", "I am stressed about placements", "I got rejected in interviews"],
    "Emotional": ["I feel lonely", "I have no friends", "I feel like giving up"],
    "Harassment": ["Someone is threatening me", "My classmates bully me"],
    "Spelling": ["hii", "helo", "i faild exam", "i hav no frnds", "i am depresd"]
}

def run_tests():
    DB_PATH = "test_checkpoints.db"
    session_id = str(uuid.uuid4())
    
    with SqliteSaver.from_conn_string(DB_PATH) as checkpointer:
        graph = build_graph(checkpointer)
        config = {"configurable": {"thread_id": session_id}}
        
        for category, inputs in TEST_INPUTS.items():
            print(f"\n=== Testing {category} ===")
            for user_input in inputs:
                profile = load_user_profile(session_id)
                memory_context = build_memory_context(session_id)
                
                state = {
                    "user_message": user_input,
                    "session_id": session_id,
                    "history": [{"role": "user", "content": user_input}],
                    "turn_count": 1,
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
                    result = graph.invoke(state, config=config)
                    response = result.get("final_response", "NO RESPONSE")
                    intent = result.get("intent", "UNKNOWN")
                    category_found = result.get("situation_category", "UNKNOWN")
                    print(f"Input: {user_input}")
                    print(f"Intent: {intent} | Category: {category_found}")
                    print(f"Sahaya: {response[:100]}...")
                except Exception as e:
                    print(f"FAILED: {user_input} | Error: {e}")

if __name__ == "__main__":
    run_tests()
