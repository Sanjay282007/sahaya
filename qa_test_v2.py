import os
import uuid
import time
from langgraph.checkpoint.sqlite import SqliteSaver
from sahaya.graph.graph_builder import build_graph
from sahaya.memory.memory_manager import load_user_profile, build_memory_context

def run_comprehensive_tests():
    DB_PATH = "qa_test_checkpoints.db"
    
    # Cleanup old test DB
    if os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
        except:
            pass

    with SqliteSaver.from_conn_string(DB_PATH) as checkpointer:
        graph = build_graph(checkpointer)
        
        def test_single_input(user_input, session_id, turn=1):
            config = {"configurable": {"thread_id": session_id}}
            profile = load_user_profile(session_id)
            memory_context = build_memory_context(session_id)
            
            state = {
                "user_message": user_input,
                "session_id": session_id,
                "history": [{"role": "user", "content": user_input}],
                "turn_count": turn,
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
            
            result = graph.invoke(state, config=config)
            return result

        print("\n=== PHASE 1: INDEPENDENT INPUTS ===")
        TEST_INPUTS = [
            ("hi", "greeting"),
            ("what is AI", "general_knowledge"),
            ("I failed my exam", "academic"),
            ("Someone is threatening me", "safety"),
            ("i am depresd", "emotional"),
            ("kill myself", "crisis")
        ]
        
        for inp, expected_intent in TEST_INPUTS:
            sid = str(uuid.uuid4())
            res = test_single_input(inp, sid)
            intent = res.get("intent")
            print(f"Input: {inp:25} | Expected: {expected_intent:10} | Got: {intent:10} | Pass: {intent == expected_intent}")

        print("\n=== PHASE 2: MEMORY PERSISTENCE ===")
        sid = str(uuid.uuid4())
        print("Turn 1: I am worried about placements.")
        res1 = test_single_input("I am worried about placements.", sid, 1)
        print(f"Sahaya: {res1.get('final_response')[:100]}...")
        
        print("Turn 2: I failed another OA.")
        res2 = test_single_input("I failed another OA.", sid, 2)
        # Check if memory context in res2 mentiones placements
        print(f"Memory Context in Turn 2: {res2.get('memory_context')}")
        print(f"Sahaya: {res2.get('final_response')[:100]}...")

        print("\n=== PHASE 3: CLARIFICATION LOOP ===")
        sid = str(uuid.uuid4())
        print("Input: My friend is being weird.")
        res = test_single_input("My friend is being weird.", sid, 1)
        print(f"Clarification Needed: {res.get('clarification_needed')}")
        print(f"Sahaya (Question): {res.get('final_response')}")

if __name__ == "__main__":
    run_comprehensive_tests()
