from langchain_core.prompts import ChatPromptTemplate
from sahaya.config.llm import get_llm
from sahaya.schemas.models import AcademicGuidance
from sahaya.graph.state import SahayaState

_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are an academic guide. Provide concise, actionable study or stress-management solutions. "
     "Limit response to 1-2 direct sentences."),
    ("human", "User: {message}"),
])

def academic_node(state: SahayaState) -> dict:
    if state.get("situation_category") not in {"exam_stress", "academic_pressure", "study_habits"}:
        return {}

    msg = state.get("normalised_message") or state.get("user_message", "")
    try:
        llm = get_llm().with_structured_output(AcademicGuidance)
        result = llm.invoke(_PROMPT.format_messages(message=msg))
    except Exception:
        try:
            llm = get_llm(use_fallback=True).with_structured_output(AcademicGuidance)
            result = llm.invoke(_PROMPT.format_messages(message=msg))
        except Exception:
            return {
                "academic_guidance": {
                    "stress_reframe": "Academic pressure can be really heavy, but you're not defined by one exam.",
                    "study_strategies": ["Try the Pomodoro technique.", "Focus on one small topic at a time."],
                    "wellbeing_tips": ["Take breaks.", "Get some sleep."]
                }
            }

    return {
        "academic_guidance": {
            "stress_reframe": result.stress_reframe,
            "study_strategies": result.study_strategies,
            "wellbeing_tips": result.wellbeing_tips,
        }
    }
