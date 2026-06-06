from sqlalchemy import Column, Boolean, String, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import uuid

from app.database import Base


class PromptFacts(Base):
    """PromptFacts model - stores evaluation facts for messages."""
    __tablename__ = "prompt_facts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    message_id = Column(UUID(as_uuid=True), ForeignKey("messages.id"), nullable=False, index=True, unique=True)
    
    # 12 evaluation fact columns (boolean and categorical)
    is_helpful = Column(Boolean, nullable=True)
    is_clear = Column(Boolean, nullable=True)
    is_accurate = Column(Boolean, nullable=True)
    is_complete = Column(Boolean, nullable=True)
    
    tone_category = Column(String(50), nullable=True)  # "professional", "casual", etc.
    complexity_level = Column(String(50), nullable=True)  # "simple", "moderate", "complex"
    
    contains_code = Column(Boolean, nullable=True)
    is_reproducible = Column(Boolean, nullable=True)
    
    relevance_score = Column(Integer, nullable=True)  # 0-100
    confidence_score = Column(Integer, nullable=True)  # 0-100
    
    has_examples = Column(Boolean, nullable=True)
    addresses_requirements = Column(Boolean, nullable=True)
    
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    
    # Relationships
    message = relationship("Message", back_populates="prompt_facts")
    
    def __repr__(self):
        return f"<PromptFacts(id={self.id}, message_id={self.message_id})>"
