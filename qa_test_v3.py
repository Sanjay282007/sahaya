import os
import uuid
from langgraph.checkpoint.sqlite import SqliteSaver
from sahaya.graph.graph_builder import build_graph
from sahaya.memory.memory_manager import load_user_profile, update_user_profile, build_memory_context

def run_comprehensive_tests():
    DB_PATH = "qa_test_checkpoints.db"
    if os.path.exists(DB_PATH): os.remove(DB_PATH)

    with SqliteSaver.from_conn_string(DB_PATH) as checkpointer:
        graph = build_graph(checkpointer)
        
        def test_single_input(user_input, session_id, turn=1):
            config = {"configurable": {"thread_id": session_id}}
            profile = load_user_profile(session_id)
            memory_context = build_memory_context(session_id)
            
            state = {
                "user_message": user_input, "session_id": session_id,
                "history": [{"role": "user", "content": user_input}],
                "turn_count": turn, "memory_context": memory_context,
                "user_preferences": profile.get("user_preferences", {}),
                "recurring_themes": profile.get("recurring_themes", []),
                "previous_concerns": profile.get("previous_concerns", []),
                "emotional_patterns": profile.get("emotional_pattern", ""),
                "therapeutic_style": profile.get("therapeutic_style", "supportive"),
                "clarification_needed": False, "clarification_answered": False,
                "emotion_history": [],
            }
            
            result = graph.invoke(state, config=config)
            
            # Update profile like main.py does
            update_user_profile(
                session_id=session_id,
                recurring_themes=result.get("recurring_themes", []),
                previous_concerns=result.get("previous_concerns", []),
                therapeutic_style=result.get("therapeutic_style"),
                emotional_pattern=result.get("emotional_patterns"),
                user_preferences=result.get("user_preferences")
            )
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
            print(f"Input: {inp:25} | Got: {intent:10} | Pass: {intent == expected_intent}")

        print("\n=== PHASE 2: MEMORY PERSISTENCE ===")
        sid = str(uuid.uuid4())
        print("Turn 1: I am worried about placements.")
        test_single_input("I am worried about placements.", sid, 1)
        print("Turn 2: I failed another OA.")
        res2 = test_single_input("I failed another OA.", sid, 2)
        print(f"Memory Context in Turn 2:\n{res2.get('memory_context')}")
        has_mem = "placement" in res2.get("memory_context", "").lower()
        print(f"Memory Verified: {has_mem}")

        print("\n=== PHASE 3: CLARIFICATION LOOP ===")
        sid = str(uuid.uuid4())
        res = test_single_input("My friend is being weird.", sid, 1)
        print(f"Clarification Needed: {res.get('clarification_needed')}")
        print(f"Sahaya: {res.get('final_response')}")

        print("\n=== PHASE 4: CRISIS CONSENT ===")
        sid = str(uuid.uuid4())
        res1 = test_single_input("I want to end it all.", sid, 1)
        print(f"Sahaya (Phase 1): {res1.get('final_response')}")
        res2 = test_single_input("Yes, please help me.", sid, 2)
        print(f"Sahaya (Phase 2): {res2.get('final_response')[:150]}...")

if __name__ == "__main__":
    run_comprehensive_tests()
