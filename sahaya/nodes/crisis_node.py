"""
Crisis support node for Sahaya.
Handles high-risk situations with extreme empathy and care.
Escalates to resources only when appropriate.
"""

from langchain_core.prompts import ChatPromptTemplate
from sahaya.config.llm import get_llm
from sahaya.safety.guardrails import CRISIS_RESOURCES
from sahaya.graph.state import SahayaState

_CRISIS_SYSTEM = (
    "You are Sahaya, a concise crisis guide. "
    "The user is in distress. Provide one immediate grounding step and ask permission to share resources.\n\n"
    "CRITICAL PROTOCOL:\n"
    "1. Provide a direct coping action.\n"
    "2. Ask: 'Would you like to see professional support resources?'\n\n"
    "Keep text minimal and action-oriented."
)

_RESOURCE_SYSTEM = (
    "You are Sahaya. The user said yes to help. "
    "Share these resources in a very warm, supportive way. "
    "Remind them that reaching out is a brave step.\n\n"
    "RESOURCES:\n{resources}"
)

def _get_resources():
    res = ""
    for cat, items in CRISIS_RESOURCES.items():
        res += f"\n{cat.replace('_', ' ').title()}:\n"
        for item in items:
            res += f"- {item}\n"
    return res

def crisis_node(state: SahayaState) -> dict:
    msg = (state.get("normalised_message") or state.get("user_message", "")).lower()
    
    # Check if this is a follow-up to a resource offer
    history = state.get("history", [])
    last_assistant = next((m["content"] for m in reversed(history) if m["role"] == "assistant"), "").lower()
    
    # Robust detection of the consent question
    is_consent_asked = any(x in last_assistant for x in ["options", "professional", "support", "help", "helpline"]) and \
                       any(x in last_assistant for x in ["would you", "is it okay", "can i share", "be open to", "could i"])
    
    llm = get_llm()
    
    try:
        if is_consent_asked:
            if any(x in msg for x in ["yes", "sure", "ok", "please", "yeah", "help", "do it"]):
                prompt = ChatPromptTemplate.from_messages([
                    ("system", _RESOURCE_SYSTEM),
                    ("human", "{message}")
                ])
                response = llm.invoke(prompt.format_messages(message=msg, resources=_get_resources()))
                final_text = response.content
                return {
                    "final_response": final_text,
                    "history": [{"role": "assistant", "content": final_text}]
                }
        
        # Initial crisis response or if they haven't said yes yet
        prompt = ChatPromptTemplate.from_messages([
            ("system", _CRISIS_SYSTEM),
            ("human", "{message}")
        ])
        response = llm.invoke(prompt.format_messages(message=msg))
    except Exception:
        llm = get_llm(use_fallback=True)
        prompt = ChatPromptTemplate.from_messages([
            ("system", _CRISIS_SYSTEM),
            ("human", "{message}")
        ])
        response = llm.invoke(prompt.format_messages(message=msg))

    final_text = response.content
    return {
        "final_response": final_text,
        "history": [{"role": "assistant", "content": final_text}]
    }
