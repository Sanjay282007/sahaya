from langchain_core.prompts import ChatPromptTemplate
from sahaya.config.llm import get_llm
from sahaya.schemas.models import WellbeingAssessment
from sahaya.graph.state import SahayaState

_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are a wellness specialist for Sahaya. "
     "Assess the user's wellbeing based on their interaction. "
     "Score: 1 (severe) to 10 (thriving). "
     "Identify warning signs and gentle coping ideas. "
     "NEVER diagnose or give medical advice."),
    ("human", "User: {message}\nEmotion: {emotion}\nSituation: {category}"),
])

def wellbeing_node(state: SahayaState) -> dict:
    msg = state.get("normalised_message") or state.get("user_message", "")
    try:
        llm = get_llm().with_structured_output(WellbeingAssessment)
        result = llm.invoke(
            _PROMPT.format_messages(
                message=msg,
                emotion=state.get("emotion", "unknown"),
                category=state.get("situation_category", "general"),
            )
        )
    except Exception:
        try:
            llm = get_llm(use_fallback=True).with_structured_output(WellbeingAssessment)
            result = llm.invoke(
                _PROMPT.format_messages(
                    message=msg,
                    emotion=state.get("emotion", "unknown"),
                    category=state.get("situation_category", "general"),
                )
            )
        except Exception:
            return {
                "wellbeing_score": 5,
                "warning_signs": ["Could not assess correctly."],
                "coping_suggestions": ["Take some time for yourself."]
            }

    return {
        "wellbeing_score": result.wellbeing_score,
        "warning_signs": result.warning_signs,
        "coping_suggestions": result.coping_suggestions,
    }
