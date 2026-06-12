"""
Intent detection node for Sahaya.
Classifies user intent to determine the routing path.
Prioritizes casual conversation and emotional intelligence.
"""

import re
from typing import Optional
from langchain_core.prompts import ChatPromptTemplate
from sahaya.config.llm import get_llm
from sahaya.graph.state import SahayaState
from sahaya.schemas.models import IntentResult


_INTENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are an intent classifier for Sahaya, an AI companion for students.\n"
     "Classify the user message into EXACTLY ONE intent:\n"
     "  greeting        - hi, hello, good morning, how are you, who are you\n"
     "  chat            - casual small talk, jokes, daily life chit-chat, 'how are you'\n"
     "  general_knowledge - factual/explanation questions (what is X, explain Y)\n"
     "  emotional       - expressing feelings, seeking emotional support, loneliness, stress\n"
     "  career          - placement, jobs, rejections, career anxiety\n"
     "  academic        - exams, marks, study stress, college academics\n"
     "  safety          - bullying, harassment, blackmail, threats\n"
     "  crisis          - self-harm, suicidal thoughts, wanting to disappear\n"
     "Return JSON with 'intent' and 'confidence' (1-10)."),
    ("human", "Message: {message}"),
])

# ── Rule-based shortcuts ──────────────────────────────────────────

_GREETING_PATTERNS = [
    r"^\s*hi+\b", r"^\s*hello+\b", r"^\s*hey+\b", r"^\s*hola\b", 
    r"^\s*hey\s+there\b", r"^\s*hi\s+there\b",
    r"^\s*good\s*(morning|afternoon|evening|night)\b",
    r"^\s*(namaste|namaskar|salaam|sup|howdy|yo)\b",
    r"^\s*how\s+are\s+you\b",
    r"^\s*who\s+are\s+you\b",
    r"^\s*what('s| is) up\b"
]

_GREETING_RE = re.compile("|".join(_GREETING_PATTERNS), re.IGNORECASE)

def _quick_intent(msg: str) -> Optional[str]:
    msg_clean = msg.lower().strip()
    
    # Check for crisis keywords first (safety priority)
    crisis_keywords = ["kill myself", "suicide", "end my life", "want to die", "self harm", "giving up"]
    if any(k in msg_clean for k in crisis_keywords):
        return "crisis"
    
    if _GREETING_RE.match(msg_clean):
        return "greeting"
    
    return None


def intent_node(state: SahayaState) -> dict:
    msg = state.get("normalised_message") or state.get("user_message", "")
    
    # Try quick rule-based check
    quick = _quick_intent(msg)
    if quick:
        return {"intent": quick, "intent_confidence": 10}

    # Use LLM for more complex intent detection
    try:
        llm = get_llm().with_structured_output(IntentResult)
        result: IntentResult = llm.invoke(_INTENT_PROMPT.format_messages(message=msg))
        return {
            "intent": result.intent,
            "intent_confidence": result.confidence
        }
    except Exception:
        # Fallback to secondary model on failure
        try:
            llm = get_llm(use_fallback=True).with_structured_output(IntentResult)
            result: IntentResult = llm.invoke(_INTENT_PROMPT.format_messages(message=msg))
            return {
                "intent": result.intent,
                "intent_confidence": result.confidence
            }
        except Exception:
            # Final safety fallback
            return {
                "intent": "emotional",
                "intent_confidence": 5
            }
