from pydantic import BaseModel, ConfigDict
from typing import Optional

class LabValue(BaseModel):
    model_config = ConfigDict(extra="ignore")
    test_name: str
    value: float
    unit: str
    reference_range: Optional[str] = None
    flag: Optional[str] = None  # 'HIGH', 'LOW', 'CRITICAL', 'NORMAL'

class PatientContext(BaseModel):
    model_config = ConfigDict(extra="ignore")
    age: Optional[int] = None
    gender: Optional[str] = None
    location: Optional[str] = "India"
    known_conditions: Optional[list[str]] = []
    current_medications: Optional[list[str]] = []

class AnalyzeRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")
    report_id: str
    report_text: Optional[str] = None
    lab_values: list[LabValue] = []
    patient_context: PatientContext = PatientContext()
    explanation_level: str = "patient"  # child | patient | medical_student | doctor
    session_id: str
