from langchain_core.prompts import ChatPromptTemplate
from sahaya.config.llm import get_llm
from sahaya.schemas.models import SituationClassification
from sahaya.graph.state import SahayaState

_CATEGORIES = (
    "bullying, cyberbullying, harassment, blackmail, "
    "exam_stress, academic_pressure, placement_rejection, "
    "career_uncertainty, burnout, loneliness, relationship_issues, "
    "family_conflict, low_self_esteem, emotional_distress, general"
)

_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "Identify the situation category and severity. "
     f"Categories: {_CATEGORIES}. "
     "Set needs_clarification=True ONLY if the user is very vague (e.g., 'i feel weird'). "
     "If clarifying, provide a natural, friendly follow-up question."),
    ("human", "User: {message}"),
])

def situation_node(state: SahayaState) -> dict:
    msg = state.get("normalised_message") or state.get("user_message", "")
    try:
        llm = get_llm().with_structured_output(SituationClassification)
        result = llm.invoke(_PROMPT.format_messages(message=msg))
    except Exception:
        try:
            llm = get_llm(use_fallback=True).with_structured_output(SituationClassification)
            result = llm.invoke(_PROMPT.format_messages(message=msg))
        except Exception:
            return {
                "situation_category": "general",
                "situation_severity": "low",
                "clarification_needed": False,
                "clarification_question": None,
                "clarification_answered": False,
                "previous_concerns": []
            }

    return {
        "situation_category": result.category,
        "situation_severity": result.severity,
        "clarification_needed": result.needs_clarification,
        "clarification_question": result.clarification_question,
        "clarification_answered": False,
        "previous_concerns": [result.category] if result.category != "general" else []
    }
