from sqlalchemy import Column, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import uuid

from app.database import Base


class SessionScores(Base):
    """SessionScores model - stores scoring metrics for sessions."""
    __tablename__ = "session_scores"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=False, index=True, unique=True)
    
    # 8 score columns (0-100 range)
    clarity_score = Column(Integer, nullable=True)  # 0-100
    completeness_score = Column(Integer, nullable=True)  # 0-100
    accuracy_score = Column(Integer, nullable=True)  # 0-100
    relevance_score = Column(Integer, nullable=True)  # 0-100
    
    engagement_score = Column(Integer, nullable=True)  # 0-100
    helpfulness_score = Column(Integer, nullable=True)  # 0-100
    efficiency_score = Column(Integer, nullable=True)  # 0-100
    overall_score = Column(Integer, nullable=True)  # 0-100
    
    updated_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Relationships
    session = relationship("Session", back_populates="session_scores")
    
    def __repr__(self):
        return f"<SessionScores(id={self.id}, session_id={self.session_id}, overall_score={self.overall_score})>"
