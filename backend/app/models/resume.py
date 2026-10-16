from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from ..database import Base

class Resume(Base):
    __tablename__ = "resumes"
    __table_args__ = (
        Index("ix_resumes_candidate_created", "candidate_id", "created_at"),
    )

    id = Column(Integer, primary_key=True, index=True)

    file_path = Column(String(500), nullable=False)

    stored_filename = Column(String(255), nullable=True)
    original_filename = Column(String(255), nullable=True)
    content_type = Column(String(120), nullable=True)
    size_bytes = Column(Integer, nullable=False, default=0)
    raw_extracted_text = Column(Text, nullable=True)
    extracted_text = Column(Text, nullable=True)
    extraction_status = Column(String(32), nullable=False, default="pending")
    extraction_metadata_json = Column(Text, nullable=True)

    structured_json = Column(Text, nullable=True)

    structured_version = Column(Integer, nullable=False, default=1)

    ai_structured_json = Column(Text, nullable=True)
    ai_structured_version = Column(Integer, nullable=False, default=1)
    ai_model = Column(String(120), nullable=True)
    ai_generated_at = Column(DateTime(timezone=True), nullable=True)
    ai_warnings = Column(Text, nullable=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    candidate = relationship("Candidate", back_populates="resumes")
