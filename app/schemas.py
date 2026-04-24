from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class Study(BaseModel):
    study_id: str
    study_description: str
    study_date: Optional[str] = None


class Case(BaseModel):
    case_id: str
    patient_id: Optional[str] = None
    patient_name: Optional[str] = None
    current_study: Study
    prior_studies: List[Study] = Field(default_factory=list)


class PredictionRequest(BaseModel):
    challenge_id: str
    schema_version: int
    generated_at: Optional[str] = None
    cases: List[Case]


class PredictionItem(BaseModel):
    case_id: str
    study_id: str
    predicted_is_relevant: bool


class PredictionResponse(BaseModel):
    predictions: List[PredictionItem]
