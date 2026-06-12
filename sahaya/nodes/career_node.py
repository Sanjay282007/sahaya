from langchain_core.prompts import ChatPromptTemplate
from sahaya.config.llm import get_llm
from sahaya.schemas.models import CareerGuidance
from sahaya.graph.state import SahayaState

_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are a career mentor. Provide direct next steps for career growth or job searches. "
     "Keep it professional and extremely brief (max 2 sentences)."),
    ("human", "User: {message}"),
])

def career_node(state: SahayaState) -> dict:
    if state.get("situation_category") not in {"placement_rejection", "career_uncertainty", "career_growth"}:
        return {}

    msg = state.get("normalised_message") or state.get("user_message", "")
    try:
        llm = get_llm().with_structured_output(CareerGuidance)
        result = llm.invoke(_PROMPT.format_messages(message=msg))
    except Exception:
        try:
            llm = get_llm(use_fallback=True).with_structured_output(CareerGuidance)
            result = llm.invoke(_PROMPT.format_messages(message=msg))
        except Exception:
            return {
                "career_guidance": {
                    "reframe": "Career paths are rarely straight lines, and rejection is often a redirection.",
                    "immediate_steps": ["Take a moment to breathe.", "Review your resume.", "Reach out to a mentor."],
                    "resources": ["LinkedIn Learning", "Internshala"]
                }
            }

    return {
        "career_guidance": {
            "reframe": result.reframe,
            "immediate_steps": result.immediate_steps,
            "resources": result.resources,
        }
    }
