"""
Clarification node for Sahaya.
Asks a natural follow-up question when things are unclear.
"""
from sahaya.graph.state import SahayaState

def clarification_node(state: SahayaState) -> dict:
    question = state.get("clarification_question") or (
        "I want to make sure I'm following you. Could you tell me a little more about what's happening?"
    )
    return {
        "final_response": question,
        "clarification_answered": True,
        "history": [{"role": "assistant", "content": question}]
    }
