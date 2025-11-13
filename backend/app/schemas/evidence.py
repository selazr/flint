from pydantic import BaseModel
from typing import List, Optional

class EvidenceRow(BaseModel):
    combination: str
    outcome: str
    evidence_level: str
    dose: str

class Citation(BaseModel):
    id: int
    title: str
    year: int
    doi: Optional[str] = None
    pmid: Optional[str] = None

class EvidenceAnswerBase(BaseModel):
    query: str

class EvidenceAnswerCreate(EvidenceAnswerBase):
    pass

class EvidenceAnswerResponse(EvidenceAnswerBase):
    id: int
    mechanistic_summary: Optional[str]
    evidence_table: List[EvidenceRow] = []
    citations: List[Citation] = []

    class Config:
        orm_mode = True
