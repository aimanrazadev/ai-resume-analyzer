from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from ..database import Base

class Job(Base):
    __tablename__ = "jobs"
    __table_args__ = (
        Index("ix_jobs_user_status_created", "user_id", "status", "created_at"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_title = Column(String(150), nullable=False)
    short_description = Column(String(255), nullable=True)
    job_link = Column(String(255), nullable=True)
    salary_range = Column(String(50), nullable=True)
    salary_currency = Column(String(5), nullable=True)
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    variable_min = Column(Integer, nullable=True)
    variable_max = Column(Integer, nullable=True)
    location = Column(String(100), nullable=True)
    job_description = Column(Text, nullable=True)
    additional_preferences = Column(Text, nullable=True)
    non_negotiables = Column(Text, nullable=True)
    opportunity_type = Column(String(20), nullable=True)
    min_experience_years = Column(Integer, nullable=True)
    job_type = Column(String(20), nullable=True)
    job_site = Column(String(20), nullable=True)
    openings = Column(Integer, nullable=True)
    perks = Column(Text, nullable=True)
    start_date = Column(DateTime(timezone=True), nullable=True)
    duration = Column(String(100), nullable=True)
    apply_by = Column(DateTime(timezone=True), nullable=True)
    required_skills = Column(Text, nullable=True)
    status = Column(String(20), nullable=False, default="active")
    draft_data = Column(Text, nullable=True)
    draft_step = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="jobs")

    applications = relationship("Application", back_populates="job", cascade="all, delete-orphan")

