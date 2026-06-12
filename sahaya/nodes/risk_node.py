from langchain_core.prompts import ChatPromptTemplate
from sahaya.config.llm import get_llm
from sahaya.schemas.models import RiskAssessment
from sahaya.graph.state import SahayaState

_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "Assess the risk level of the user's message. "
     "Critical: Self-harm, suicide, immediate danger, severe threats. "
     "High: Major distress. "
     "Medium: Moderate stress. "
     "Low: Normal conversation, greetings, minor stress. "
     "Always err on the side of safety but avoid alarming the user unnecessarily."),
    ("human", "User: {message}\nEmotion: {emotion}\nWellbeing: {wellbeing}"),
])

def risk_node(state: SahayaState) -> dict:
    msg = state.get("normalised_message") or state.get("user_message", "")
    try:
        llm = get_llm().with_structured_output(RiskAssessment)
        result = llm.invoke(
            _PROMPT.format_messages(
                message=msg,
                emotion=state.get("emotion", "unknown"),
                wellbeing=state.get("wellbeing_score", 5),
            )
        )
    except Exception:
        try:
            llm = get_llm(use_fallback=True).with_structured_output(RiskAssessment)
            result = llm.invoke(
                _PROMPT.format_messages(
                    message=msg,
                    emotion=state.get("emotion", "unknown"),
                    wellbeing=state.get("wellbeing_score", 5),
                )
            )
        except Exception:
            return {
                "risk_level": "low",
                "risk_factors": ["Assessment failed."],
                "risk_urgency": "routine",
                "pacing_mode": "standard"
            }

    pacing = "standard"
    if result.risk_level == "critical":
        pacing = "crisis"
    elif result.risk_level == "high":
        pacing = "gentle"

    return {
        "risk_level": result.risk_level,
        "risk_factors": result.risk_factors,
        "risk_urgency": result.urgency,
        "pacing_mode": pacing,
    }
