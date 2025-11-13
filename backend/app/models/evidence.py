from sqlalchemy import Column, Integer, Text, JSON
from ..core.db import Base

class EvidenceAnswer(Base):
    __tablename__ = "evidence_answers"

    id = Column(Integer, primary_key=True, index=True)
    query = Column(Text, nullable=False)
    mechanistic_summary = Column(Text, nullable=True)
    evidence_table = Column(JSON, nullable=True)   # lista de filas
    citations = Column(JSON, nullable=True)        # lista de citas
