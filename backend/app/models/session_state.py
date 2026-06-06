from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import uuid

from app.database import Base


class SessionState(Base):
    """SessionState model - tracks the overall state of a session."""
    __tablename__ = "session_states"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=False, index=True, unique=True)
    
    goal = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    topics_json = Column(JSON, nullable=True)  # Stores topics as JSON array
    
    updated_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Relationships
    session = relationship("Session", back_populates="session_state")
    
    def __repr__(self):
        return f"<SessionState(id={self.id}, session_id={self.session_id})>"
