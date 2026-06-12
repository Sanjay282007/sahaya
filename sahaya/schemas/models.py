from pydantic import BaseModel, Field
from typing import List, Optional


class EmotionAnalysis(BaseModel):
    primary_emotion: str = Field(
        description="Dominant emotion: sad, anxious, angry, hopeful, overwhelmed, fearful, lonely, "
                    "frustrated, numb, neutral, calm, happy, excited, etc."
    )
    secondary_emotions: List[str] = Field(default_factory=list)
    intensity: int = Field(ge=1, le=10, description="Emotional intensity 1-10")
    trigger: str = Field(description="What appears to be causing this emotion")


class SituationClassification(BaseModel):
    category: str = Field(
        description=(
            "One of: bullying, cyberbullying, harassment, blackmail, "
            "exam_stress, academic_pressure, placement_rejection, "
            "career_uncertainty, burnout, loneliness, relationship_issues, "
            "family_conflict, low_self_esteem, emotional_distress, general"
        )
    )
    severity: str = Field(description="low | medium | high")
    needs_clarification: bool = Field(
        description="True ONLY if the message is genuinely too vague to determine situation"
    )
    clarification_question: Optional[str] = Field(
        default=None,
        description="A single, warm clarifying question if needs_clarification is True"
    )


class WellbeingAssessment(BaseModel):
    wellbeing_score: int = Field(ge=1, le=10, description="Overall mental wellbeing 1=very low 10=very good")
    warning_signs: List[str] = Field(default_factory=list)
    coping_suggestions: List[str] = Field(default_factory=list)
    positive_indicators: List[str] = Field(default_factory=list)


class RiskAssessment(BaseModel):
    risk_level: str = Field(description="low | medium | high | critical")
    risk_factors: List[str] = Field(default_factory=list)
    urgency: str = Field(description="routine | soon | immediate")
    reasoning: str


class LegalGuidance(BaseModel):
    applicable: bool = Field(default=True)
    rights_summary: List[str] = Field(default_factory=list)
    evidence_steps: List[str] = Field(default_factory=list)
    reporting_options: List[str] = Field(default_factory=list)
    safety_precautions: List[str] = Field(default_factory=list)
    disclaimer: str = Field(
        default="This is general awareness information, not legal advice. "
                "Please consult a qualified legal professional for your specific situation."
    )


class CareerGuidance(BaseModel):
    applicable: bool = Field(default=True)
    reframe: str = Field(description="A compassionate reframe of the career concern")
    immediate_steps: List[str] = Field(default_factory=list)
    resources: List[str] = Field(default_factory=list)


class AcademicGuidance(BaseModel):
    applicable: bool = Field(default=True)
    stress_reframe: str
    study_strategies: List[str] = Field(default_factory=list)
    wellbeing_tips: List[str] = Field(default_factory=list)


class ActionPlan(BaseModel):
    immediate_step: str = Field(description="One single gentle thing the user can do right now")
    short_term_options: List[str] = Field(
        default_factory=list, description="2-3 options for the coming days"
    )
    support_suggestion: str = Field(
        default="", description="A gentle suggestion about talking to someone"
    )


class IntentResult(BaseModel):
    intent: str = Field(
        description=(
            "One of: greeting, chat, general_knowledge, emotional, "
            "career, academic, safety, crisis"
        )
    )
    confidence: int = Field(ge=1, le=10)
