from langchain_core.prompts import ChatPromptTemplate
from sahaya.config.llm import get_llm
from sahaya.schemas.models import ActionPlan
from sahaya.graph.state import SahayaState

_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "Create a gentle, friendly action plan for the user. "
     "Focus on small, manageable steps. "
     "MANDATORY: Provide 'short_term_options' as a LIST of strings, not a single string."),
    ("human", "User: {message}\nSituation: {category}"),
])

def action_node(state: SahayaState) -> dict:
    if state.get("risk_level") == "critical":
        return {}

    msg = state.get("normalised_message") or state.get("user_message", "")
    category = state.get("situation_category", "general")
    
    try:
        llm = get_llm().with_structured_output(ActionPlan)
        result = llm.invoke(_PROMPT.format_messages(message=msg, category=category))
    except Exception:
        try:
            llm = get_llm(use_fallback=True).with_structured_output(ActionPlan)
            result = llm.invoke(_PROMPT.format_messages(message=msg, category=category))
        except Exception:
            return {
                "action_plan": {
                    "immediate_step": "Take a deep breath and be kind to yourself.",
                    "short_term_options": ["Talk to someone you trust.", "Do something that helps you relax."],
                    "support_suggestion": "Remember that you don't have to go through this alone."
                }
            }

    return {
        "action_plan": {
            "immediate_step": result.immediate_step,
            "short_term_options": result.short_term_options,
            "support_suggestion": result.support_suggestion,
        }
    }
