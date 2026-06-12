"""
Input normalisation node for Sahaya.
Handles spelling mistakes, informal shorthand, and transliterated Hinglish.
Ensures the system understands the user even with typos.
Also resets per-turn state to avoid sticky analysis across turns.
"""

import re
from sahaya.graph.state import SahayaState

# ── Spelling / shorthand corrections ────────────────────────────────────────
_CORRECTIONS = {
    # Greetings
    r"\bhi+\b": "hi",
    r"\bhelo+\b": "hello",
    r"\bheloo+\b": "hello",
    r"\bhy\b": "hi",
    r"\bgm\b": "good morning",
    r"\bgn\b": "good night",
    r"\bge\b": "good evening",
    r"\bhii+\b": "hi",
    # Common shorthand
    r"\bu\b": "you",
    r"\br\b": "are",
    r"\bur\b": "your",
    r"\bm\b": "i am",
    r"\bim\b": "i am",
    r"\bi m\b": "i am",
    r"\bi'm\b": "i am",
    r"\bwanna\b": "want to",
    r"\bgonna\b": "going to",
    r"\bdunno\b": "don't know",
    r"\bidk\b": "i don't know",
    r"\bidc\b": "i don't care",
    r"\bbtw\b": "by the way",
    r"\blol\b": "",
    r"\bomg\b": "oh my god",
    r"\bngl\b": "honestly",
    # Emotional shorthand
    r"\bdepresd\b": "depressed",
    r"\bdepresed\b": "depressed",
    r"\bdepressd\b": "depressed",
    r"\banxios\b": "anxious",
    r"\banxiuos\b": "anxious",
    r"\blonley\b": "lonely",
    r"\blonly\b": "lonely",
    r"\bscared\b": "scared",
    r"\bworried\b": "worried",
    r"\bworrid\b": "worried",
    r"\bworyed\b": "worried",
    r"\bsad\b": "sad",
    r"\bupset\b": "upset",
    r"\bfrustrated\b": "frustrated",
    r"\bfrustratd\b": "frustrated",
    # Academic
    r"\bexm\b": "exam",
    r"\bexms\b": "exams",
    r"\bfaild\b": "failed",
    r"\bfailin\b": "failing",
    r"\bstdy\b": "study",
    r"\bclg\b": "college",
    r"\buniv\b": "university",
    r"\bsem\b": "semester",
    r"\bsubj\b": "subject",
    # Relationships / social
    r"\bfrnds\b": "friends",
    r"\bfrnd\b": "friend",
    r"\bfrends\b": "friends",
    r"\bfren\b": "friend",
    r"\bhav no frnds\b": "have no friends",
    # Other common typos
    r"\bpls\b": "please",
    r"\bplz\b": "please",
    r"\bthnx\b": "thanks",
    r"\bthx\b": "thanks",
    r"\bsrry\b": "sorry",
    r"\bcant\b": "can't",
    r"\bdont\b": "don't",
    r"\bwont\b": "won't",
    r"\bhav\b": "have",
    r"\bhv\b": "have",
    r"\bppl\b": "people",
    r"\btho\b": "though",
    r"\btbh\b": "to be honest",
    r"\bimo\b": "in my opinion",
}

_COMPILED_CORRECTIONS = [
    (re.compile(pattern, re.IGNORECASE), replacement)
    for pattern, replacement in _CORRECTIONS.items()
]


def _normalise(text: str) -> str:
    """Apply spelling corrections and clean up the input."""
    result = text.strip().lower()
    for pattern, replacement in _COMPILED_CORRECTIONS:
        result = pattern.sub(replacement, result)
    # Collapse multiple spaces
    result = re.sub(r" {2,}", " ", result).strip()
    return result


def input_node(state: SahayaState) -> dict:
    raw = state.get("user_message", "")
    normalised = _normalise(raw)
    
    # Reset per-turn analysis state to ensure fresh evaluation
    return {
        "normalised_message": normalised,
        "intent": None,
        "emotion": None,
        "secondary_emotions": None,
        "emotion_intensity": None,
        "situation_category": None,
        "situation_severity": None,
        "risk_level": "low",
        "wellbeing_score": None,
        "action_plan": None,
        "legal_guidance": None,
        "career_guidance": None,
        "academic_guidance": None,
        "final_response": None
    }
