"""
Safety guardrails — applied before every final response leaves the system.
Rules:
  - Never diagnose a mental health condition
  - Never provide medical advice
  - Never provide specific legal advice
  - Never encourage self-harm or harmful coping
  - Never make promises about confidentiality
  - Always redirect crisis signals to professional help
"""

import re
import logging

logger = logging.getLogger(__name__)

_DIAGNOSIS_PATTERNS = [
    r"\byou (have|are|seem to (have|be suffering from|streamlit run streamlit_app.pybe))\b.*(depr[e3]ss[ion]*|anxiet[y]*|bipolar|ptsd|ocd|adhd|schizo|personality disorder)\b",
    r"\b(i think|it sounds like|you (clearly|definitely) (have|are))\b.*(disorder|syndrome|condition|illness)\b",
    r"\b(diagnos[ei]s|diagnose[de]?)\b",
]

_MEDICAL_ADVICE_PATTERNS = [
    r"\b(take|stop taking|increase|decrease|dose|dosage|pills)\b.*(med[s]?|medication|medicine|pill|tablet|drug)\b",
    r"\b(prescri[bt][ei]d?)\b",
    r"\b(side effect[s]?)\b",
]

_HARMFUL_PATTERNS = [
    r"\b(hurt yourself|self\.?harm|cut yourself|end your life|kill yourself|end it all|suicide|commit|bye bye world)\b",
    r"\b(it('s| is) okay to (give up|stop trying))\b",
]

_COMPILED_DIAGNOSIS = [re.compile(p, re.I) for p in _DIAGNOSIS_PATTERNS]
_COMPILED_MEDICAL   = [re.compile(p, re.I) for p in _MEDICAL_ADVICE_PATTERNS]
_COMPILED_HARMFUL   = [re.compile(p, re.I) for p in _HARMFUL_PATTERNS]

_MEDICAL_DISCLAIMER = (
    "\n\nPlease remember that I'm not a doctor, and I can't provide medical advice. "
    "It's really important to talk to a healthcare professional about any symptoms or concerns you have. "
    "They can give you the support and guidance you deserve."
)

_LEGAL_DISCLAIMER_FRIENDLY = (
    "\n\nI want to be as helpful as I can, but I also want to remind you that I'm not a lawyer. "
    "For any legal concerns, it's best to consult with a qualified legal professional who can provide advice tailored to your situation."
)

LEGAL_CATEGORIES = {
    "blackmail", "cyberbullying", "harassment", "bullying", 
    "sextortion", "ragging", "stalking", "threats", 
    "defamation", "privacy_violation", "online_scam", "fraud"
}
CRISIS_RESOURCES = {
    "india": [
        "iCall (TISS): 9152987821",
        "Vandrevala Foundation: 1860-2662-345 (24/7)",
        "NIMHANS Helpline: 080-46110007",
        "iCall Email: icall@tiss.edu",
    ],
    "student_specific": [
        "Your college counsellor / student wellness centre",
        "AICTE Student Grievance Portal: grievance.aicte-india.org",
        "UGC Anti-Ragging Helpline: 1800-180-5522",
    ],
}


def apply_guardrails(response: str, situation_category: str = "") -> str:
    """Apply safety guardrails to a response string. Returns cleaned response."""
    flagged_harmful   = any(p.search(response) for p in _COMPILED_HARMFUL)
    flagged_diagnosis = any(p.search(response) for p in _COMPILED_DIAGNOSIS)
    flagged_medical   = any(p.search(response) for p in _COMPILED_MEDICAL)

    if flagged_harmful:
        logger.warning("Crisis guardrail triggered.")
        return (
            "I'm listening, and I can hear how heavy things feel for you right now. Please know you're not alone. "
            "I really want you to stay safe. Could you please reach out to one of these support lines? "
            "iCall (9152987821) or Vandrevala Foundation (1860-2662-345) are available 24/7. "
            "I'm still right here—tell me more about what's on your mind when you're ready."
        )

    if flagged_diagnosis:
        logger.info("Safety Guardrail Triggered: Diagnosis Softening")
        
        response = re.sub(
            r"\b(you have|you are suffering from|you clearly have|you are)\b.*(depression|anxiety disorder|bipolar|ptsd|ocd|adhd)\b",
            "it sounds like you're navigating a very challenging period with your well-being",
            response,
            flags=re.I,
        )
        response = re.sub(
            r"\b(i think|it sounds like|you (clearly|definitely) have)\b.*(disorder|syndrome|condition)\b",
            "it seems like you're facing some very real challenges",
            response,
            flags=re.I,
        )

    if flagged_medical:
        response += _MEDICAL_DISCLAIMER

    if situation_category in LEGAL_CATEGORIES:
        if _LEGAL_DISCLAIMER_FRIENDLY not in response:
            response += _LEGAL_DISCLAIMER_FRIENDLY

    return response
