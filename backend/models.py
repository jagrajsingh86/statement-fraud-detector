from typing import Optional, Any
from pydantic import BaseModel, Field


class CheckResult(BaseModel):
    check_name: str
    check_id: str
    status: str  # pass | warning | fail | error | skipped
    risk_contribution: float = 0.0
    summary: str = ""
    details: list[str] = Field(default_factory=list)
    evidence: Optional[dict[str, Any]] = None


class DuplicateMatch(BaseModel):
    analysis_id: str
    student_name: str
    filename: str
    match_type: str
    similarity: float
    created_at: str


class AnalysisReport(BaseModel):
    analysis_id: str
    filename: str
    student_name: str
    student_id: Optional[str] = None
    claimed_bank: Optional[str] = None
    claimed_country: Optional[str] = None
    risk_score: float
    risk_level: str
    status: str = "complete"
    checks: list[CheckResult] = Field(default_factory=list)
    duplicate_matches: list[DuplicateMatch] = Field(default_factory=list)
    extracted_data: dict[str, Any] = Field(default_factory=dict)
    processing_time_seconds: float = 0.0
    created_at: str
    page_count: int = 0
    file_size_bytes: int = 0


class HistoryItem(BaseModel):
    analysis_id: str
    student_name: str
    student_id: Optional[str] = None
    filename: str
    risk_score: float
    risk_level: str
    status: str
    created_at: str
