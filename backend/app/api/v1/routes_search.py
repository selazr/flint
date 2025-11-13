from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ...core.db import get_db
from ...schemas.evidence import (
    EvidenceAnswerCreate,
    EvidenceAnswerResponse,
    EvidenceRow,
    Citation,
)
from ...models.evidence import EvidenceAnswer

router = APIRouter()

@router.post("/ask", response_model=EvidenceAnswerResponse)
def ask_nutrition(
    payload: EvidenceAnswerCreate,
    db: Session = Depends(get_db),
):
    # Datos de ejemplo por ahora
    demo_rows = [
        EvidenceRow(
            combination="Inulin + resistant dextrin",
            outcome="↓ fasting glucose (-8.2 mg/dL)",
            evidence_level="strong",
            dose="5–10 g/day",
        )
    ]

    demo_citations = [
        Citation(
            id=1,
            title="Effects of resistant dextrin on metabolic parameters in adults with prediabetes",
            year=2021,
            doi="10.1234/demo-doi",
            pmid="12345678",
        )
    ]

    db_obj = EvidenceAnswer(
        query=payload.query,
        mechanistic_summary=(
            "Prebiotic fibres modulate gut microbiota and increase SCFA production, "
            "improving insulin sensitivity and glucose control."
        ),
        evidence_table=[row.dict() for row in demo_rows],
        citations=[c.dict() for c in demo_citations],
    )

    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)

    return EvidenceAnswerResponse(
        id=db_obj.id,
        query=db_obj.query,
        mechanistic_summary=db_obj.mechanistic_summary,
        evidence_table=demo_rows,
        citations=demo_citations,
    )
