from pydantic import BaseModel, ConfigDict
from typing import Optional

class PanelRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")
    report_id: str
    report_summary: str
    patient_context: dict
    original_values: dict
    session_id: str

class Citation(BaseModel):
    model_config = ConfigDict(extra="ignore")
    title: str
    source: str
    snippet: str
    strength: str  # 'Strong' | 'Moderate' | 'Observational'

class ExpertMessage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    expert: str        # 'cardiologist' | 'nutritionist' | 'lifestyle' | 'synthesizer'
    display_name: str
    round: int         # 1=opinion, 2=rebuttal, 3=synthesis
    message: str
    citations: list[Citation]
    consensus_score: Optional[int] = None      # only on synthesizer
    consensus_summary: Optional[str] = None    # only on synthesizer
    key_disagreements: Optional[list[str]] = None  # only on synthesizer

class PanelResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    panel_id: str
    messages: list[ExpertMessage]
    consensus_score: int
    consensus_summary: str
    key_disagreements: list[str]
    disclaimer: str
