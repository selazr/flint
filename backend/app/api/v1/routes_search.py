from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ...core.db import get_db
from ...schemas.evidence import (
    EvidenceAnswerCreate,
    EvidenceAnswerResponse,
    EvidenceRow,
    Citation,
)
from ...models.evidence import EvidenceAnswer
from ...services.llm import generate_evidence_brief

router = APIRouter()


@router.post("/ask", response_model=EvidenceAnswerResponse)
def ask_nutrition(
    payload: EvidenceAnswerCreate,
    db: Session = Depends(get_db),
):
    """
    Recibe una query, llama al LLM para generar el brief,
    lo guarda en la BD y devuelve el resultado.
    """
    query = payload.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query must not be empty.")

    try:
        brief = generate_evidence_brief(query)
    except Exception as e:
        # En producción aquí loguearíamos el error
        raise HTTPException(
            status_code=500,
            detail=f"Error calling LLM: {e}",
        )

    # Convertir dicts genéricos a nuestros esquemas Pydantic
    evidence_rows = [
        EvidenceRow(
            combination=row.get("combination", ""),
            outcome=row.get("outcome", ""),
            evidence_level=row.get("evidence_level", "unknown"),
            dose=row.get("dose", ""),
        )
        for row in brief.get("evidence_table", [])
    ]

    citations = [
        Citation(
            id=cit.get("id", i + 1),
            title=cit.get("title", ""),
            year=int(cit.get("year", 0) or 0),
            doi=cit.get("doi"),
            pmid=cit.get("pmid"),
        )
        for i, cit in enumerate(brief.get("citations", []))
    ]

    db_obj = EvidenceAnswer(
        query=query,
        mechanistic_summary=brief.get("mechanistic_summary", ""),
        evidence_table=[row.dict() for row in evidence_rows],
        citations=[c.dict() for c in citations],
    )

    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)

    return EvidenceAnswerResponse(
        id=db_obj.id,
        query=db_obj.query,
        mechanistic_summary=db_obj.mechanistic_summary,
        evidence_table=evidence_rows,
        citations=citations,
    )
