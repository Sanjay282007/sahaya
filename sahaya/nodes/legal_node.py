from langchain_core.prompts import ChatPromptTemplate
from sahaya.config.llm import get_llm
from sahaya.schemas.models import LegalGuidance
from sahaya.graph.state import SahayaState

_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are a safety guide. Provide direct, factual steps for handling safety issues (reporting, evidence). "
     "Be extremely concise and professional. Use a disclaimer. No conversational chat."),
    ("human", "User: {message}\nSituation: {category}"),
])

def legal_node(state: SahayaState) -> dict:
    if state.get("situation_category") not in {"blackmail", "cyberbullying", "harassment", "bullying"}:
        return {}

    msg = state.get("normalised_message") or state.get("user_message", "")
    category = state.get("situation_category")
    
    try:
        llm = get_llm().with_structured_output(LegalGuidance)
        result = llm.invoke(_PROMPT.format_messages(message=msg, category=category))
    except Exception:
        try:
            llm = get_llm(use_fallback=True).with_structured_output(LegalGuidance)
            result = llm.invoke(_PROMPT.format_messages(message=msg, category=category))
        except Exception:
            # Final safety fallback to avoid crash
            return {
                "legal_guidance": {
                    "rights_summary": ["You have the right to be safe."],
                    "evidence_steps": ["Keep a record of all incidents."],
                    "reporting_options": ["Consider talking to a trusted adult or reporting to authorities."],
                    "safety_precautions": ["Protect your privacy and stay safe."],
                    "disclaimer": "I hit an error providing detailed info, but please prioritize your safety."
                }
            }

    return {
        "legal_guidance": {
            "rights_summary": result.rights_summary,
            "evidence_steps": result.evidence_steps,
            "reporting_options": result.reporting_options,
            "safety_precautions": result.safety_precautions,
            "disclaimer": result.disclaimer,
        }
    }
