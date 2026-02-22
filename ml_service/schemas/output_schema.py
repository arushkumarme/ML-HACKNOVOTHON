from pydantic import BaseModel, ConfigDict
from typing import Optional

class EvidenceSource(BaseModel):
    model_config = ConfigDict(extra="ignore")
    title: str
    source: str
    url: Optional[str] = None
    snippet: str
    strength: str  # 'Strong' | 'Moderate' | 'Observational'

class RiskFlag(BaseModel):
    model_config = ConfigDict(extra="ignore")
    test_name: str
    value: float
    unit: str
    flag_type: str  # 'CRITICAL_HIGH' | 'CRITICAL_LOW' | 'BORDERLINE' | 'PREGNANCY_RISK'
    message: str

class ActionStep(BaseModel):
    model_config = ConfigDict(extra="ignore")
    category: str  # 'IMMEDIATE' | 'MONITORING' | 'LIFESTYLE' | 'FOLLOW_UP'
    instruction: str
    priority: int  # 1 = highest

class AnalyzeResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    report_id: str
    explanation: str
    risk_level: str  # 'LOW' | 'MODERATE' | 'HIGH' | 'CRITICAL'
    confidence_score: int  # 0-100
    confidence_label: str  # 'High' | 'Moderate' | 'Low' | 'Insufficient'
    evidence_sources: list[EvidenceSource]
    risk_flags: list[RiskFlag]
    action_plan: list[ActionStep]
    doctor_review_recommended: bool
    uncertainty_flags: list[str]
    disclaimer: str
    model_version: str
    processing_timestamp: str
