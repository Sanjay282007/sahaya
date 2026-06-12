"""
Sahaya — LangGraph workflow.

Flow:
  normalise_input
    → detect_intent
        → [greeting/chat/general_knowledge] → companion_response → END
        → [needs_analysis] → analyze_emotion
            → classify_situation
                → [clarification?] clarify → END
                → assess_wellbeing
                    → assess_risk
                        → [critical]  → crisis_support → END
                        → [legal]     → legal_support → action_planning → companion_response → END
                        → [career]    → career_support → action_planning → companion_response → END
                        → [academic]  → academic_support → action_planning → companion_response → END
                        → [general]   → action_planning → companion_response → END
"""

from langgraph.graph import StateGraph, END
from sahaya.graph.state import SahayaState
from sahaya.nodes.input_node import input_node
from sahaya.nodes.intent_node import intent_node
from sahaya.nodes.emotion_node import emotion_node
from sahaya.nodes.situation_node import situation_node
from sahaya.nodes.clarification_node import clarification_node
from sahaya.nodes.wellbeing_node import wellbeing_node
from sahaya.nodes.risk_node import risk_node
from sahaya.nodes.crisis_node import crisis_node
from sahaya.nodes.legal_node import legal_node
from sahaya.nodes.career_node import career_node
from sahaya.nodes.academic_node import academic_node
from sahaya.nodes.action_node import action_node
from sahaya.nodes.companion_node import companion_node
from sahaya.nodes.knowledge_node import knowledge_node


# ── Routing functions ────────────────────────────────────────────────────────

def _route_after_intent(state: SahayaState) -> str:
    intent = state.get("intent", "general")
    if intent == "general_knowledge":
        return "knowledge"
    if intent in {"greeting", "chat"}:
        return "direct_chat"
    return "analyse"


def _route_after_situation(state: SahayaState) -> str:
    if state.get("clarification_needed") and not state.get("clarification_answered"):
        return "clarify"
    return "continue"


def _route_after_risk(state: SahayaState) -> str:
    level = state.get("risk_level", "low")
    if level == "critical":
        return "crisis"

    category = state.get("situation_category", "general")
    if category in {"blackmail", "cyberbullying", "harassment", "bullying"}:
        return "legal"
    if category in {"placement_rejection", "career_uncertainty", "career_growth"}:
        return "career"
    if category in {"exam_stress", "academic_pressure", "study_habits"}:
        return "academic"
    return "general"


# ── Graph builder ────────────────────────────────────────────────────────────

def build_graph(checkpointer) -> StateGraph:
    builder = StateGraph(SahayaState)

    # Define Nodes
    builder.add_node("normalise_input",    input_node)
    builder.add_node("detect_intent",      intent_node)
    builder.add_node("analyze_emotion",    emotion_node)
    builder.add_node("classify_situation", situation_node)
    builder.add_node("clarify",            clarification_node)
    builder.add_node("assess_wellbeing",   wellbeing_node)
    builder.add_node("assess_risk",        risk_node)
    builder.add_node("crisis_support",     crisis_node)
    builder.add_node("legal_support",      legal_node)
    builder.add_node("career_support",     career_node)
    builder.add_node("academic_support",   academic_node)
    builder.add_node("action_planning",    action_node)
    builder.add_node("companion_response", companion_node)
    builder.add_node("knowledge_response", knowledge_node)

    # Set Entry Point
    builder.set_entry_point("normalise_input")
    
    # Normalise -> Intent
    builder.add_edge("normalise_input", "detect_intent")

    # Intent Routing
    builder.add_conditional_edges(
        "detect_intent",
        _route_after_intent,
        {
            "direct_chat": "companion_response",
            "knowledge":   "knowledge_response",
            "analyse":     "analyze_emotion",
        },
    )

    # Analysis Flow
    builder.add_edge("analyze_emotion", "classify_situation")

    builder.add_conditional_edges(
        "classify_situation",
        _route_after_situation,
        {
            "clarify":  "clarify",
            "continue": "assess_wellbeing",
        },
    )
    
    # Clarification loop usually ends the turn with a question
    builder.add_edge("clarify", END)

    builder.add_edge("assess_wellbeing", "assess_risk")

    # Risk-based Specialist Routing
    builder.add_conditional_edges(
        "assess_risk",
        _route_after_risk,
        {
            "crisis":   "crisis_support",
            "legal":    "legal_support",
            "career":   "career_support",
            "academic": "academic_support",
            "general":  "action_planning",
        },
    )

    # Terminal or Action Planning
    builder.add_edge("crisis_support",   END)
    builder.add_edge("legal_support",    "action_planning")
    builder.add_edge("career_support",   "action_planning")
    builder.add_edge("academic_support", "action_planning")

    # Action -> Final Response
    builder.add_edge("action_planning",    "companion_response")
    builder.add_edge("knowledge_response", END)
    builder.add_edge("companion_response", END)

    return builder.compile(checkpointer=checkpointer)
