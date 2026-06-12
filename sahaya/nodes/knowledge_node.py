"""
Knowledge node for Sahaya.
Handles factual and explanation questions (what is X, explain Y).
Routes cleanly without triggering emotional analysis.
"""

from langchain_core.prompts import ChatPromptTemplate
from sahaya.config.llm import get_llm
from sahaya.graph.state import SahayaState

_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are Sahaya, a concise personal guide. "
     "The user has a factual or educational query. "
     "Provide a direct, high-level summary in 1-2 sentences maximum. "
     "Focus on the core solution or definition. "
     "No conversational filler or invitations for chat. "
     "Do NOT ask how they are feeling. Do NOT analyse emotions. "
     "Memory context (use if relevant):\n{memory_context}"),
    ("human", "{message}"),
])

def knowledge_node(state: SahayaState) -> dict:
    msg = state.get("normalised_message") or state.get("user_message", "")
    memory_context = state.get("memory_context") or ""

    llm = get_llm()
    try:
        response = llm.invoke(_PROMPT.format_messages(
            message=msg,
            memory_context=memory_context,
        ))
    except Exception:
        llm = get_llm(use_fallback=True)
        try:
            response = llm.invoke(_PROMPT.format_messages(
                message=msg,
                memory_context=memory_context,
            ))
        except Exception:
            return {"final_response": "I'd be happy to help explain that! Could you rephrase so I can give you the best answer?"}

    return {"final_response": response.content}
