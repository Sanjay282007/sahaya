"""
Companion node — The heart of Sahaya.
Ensures Sahaya sounds like a warm, supportive friend.
"""

from langchain_core.prompts import ChatPromptTemplate
from sahaya.config.llm import get_llm
from sahaya.safety.guardrails import apply_guardrails
from sahaya.graph.state import SahayaState

_SYSTEM_FRIEND = (
    "You are Sahaya, a concise personal guide. Your role is to provide immediate, actionable solutions.\n\n"
    "GUIDELINES:\n"
    "- Directness: Give a solution or next step immediately. No 'I understand' or 'I hear you'.\n"
    "- Keep responses extremely concise (max 2 sentences).\n"
    "- Greetings: If the user just says hi, briefly acknowledge and ask what problem you can help guide them through.\n"
    "- Distress: Only provide resources if the intent is clearly crisis or high-risk.\n\n"
    "INTENT: {intent}\n"
    "MEMORY CONTEXT:\n{memory_context}\n\n"
    "Focus entirely on being a practical guide, not a conversational partner."
)

_HUMAN = (
    "Recent history:\n{history_text}\n\n"
    "User: {message}"
)

def _build_history_text(state: SahayaState) -> str:
    history = state.get("history", [])
    return "\n".join(
        f"{'Sahaya' if m['role'] == 'assistant' else 'User'}: {m['content']}"
        for m in history[-5:]
    ) or "Start of conversation."

def companion_node(state: SahayaState) -> dict:
    if state.get("risk_level") == "critical":
        return {}

    intent = state.get("intent", "chat")
    msg = state.get("normalised_message") or state.get("user_message", "")
    history_text = _build_history_text(state)
    memory_context = state.get("memory_context") or "We're just getting to know each other."

    prompt = ChatPromptTemplate.from_messages([
        ("system", _SYSTEM_FRIEND),
        ("human", _HUMAN),
    ])

    llm = get_llm()
    try:
        response = llm.invoke(prompt.format_messages(
            intent=intent,
            memory_context=memory_context,
            history_text=history_text,
            message=msg,
        ))
    except Exception:
        llm = get_llm(use_fallback=True)
        response = llm.invoke(prompt.format_messages(
            intent=intent,
            memory_context=memory_context,
            history_text=history_text,
            message=msg,
        ))

    final_text = apply_guardrails(response.content, state.get("situation_category", ""))
    
    return {
        "final_response": final_text,
        "history": [{"role": "assistant", "content": final_text}]
    }
