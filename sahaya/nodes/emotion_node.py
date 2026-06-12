"""
Emotion analysis node for Sahaya.
Analyzes the emotional tone with empathy.
"""

import re
from langchain_core.prompts import ChatPromptTemplate
from sahaya.config.llm import get_llm
from sahaya.schemas.models import EmotionAnalysis
from sahaya.graph.state import SahayaState

_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are an emotional intelligence expert for Sahaya. "
     "Identify the user's primary and secondary emotions. "
     "Be empathetic. Do NOT diagnose anything. "
     "History trend: {emotion_trend}"),
    ("human", "User message: {message}"),
])

def emotion_node(state: SahayaState) -> dict:
    msg = state.get("normalised_message") or state.get("user_message", "")
    
    # LLM-based analysis for emotional inputs
    trend_summary = "First turn."
    if state.get("emotion_history"):
        last = state["emotion_history"][-3:]
        trend_summary = "; ".join(f"{e['emotion']} ({e['intensity']})" for e in last)

    try:
        llm = get_llm().with_structured_output(EmotionAnalysis)
        result = llm.invoke(
            _PROMPT.format_messages(message=msg, emotion_trend=trend_summary)
        )
    except Exception:
        try:
            llm = get_llm(use_fallback=True).with_structured_output(EmotionAnalysis)
            result = llm.invoke(
                _PROMPT.format_messages(message=msg, emotion_trend=trend_summary)
            )
        except Exception:
            return {
                "emotion": "neutral",
                "secondary_emotions": [],
                "emotion_intensity": 1,
                "emotion_trigger": "unknown",
                "emotion_history": [{"emotion": "neutral", "intensity": 1, "turn": state.get("turn_count", 0)}]
            }

    new_entry = {
        "emotion": result.primary_emotion,
        "intensity": result.intensity,
        "turn": state.get("turn_count", 0),
    }

    return {
        "emotion": result.primary_emotion,
        "secondary_emotions": result.secondary_emotions,
        "emotion_intensity": result.intensity,
        "emotion_trigger": result.trigger,
        "emotion_history": [new_entry],
    }

