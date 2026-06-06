"""
Evaluator Service for analyzing prompts and calculating scores.
"""
from sqlalchemy.orm import Session
from app.models.message import Message
from app.models.prompt_facts import PromptFacts
from app.models.session_scores import SessionScores
from app.services.llm_service import LLMService


class EvaluatorService:
    """Service for evaluating prompts and calculating quality scores."""

    def __init__(self):
        self.llm_service = LLMService()

    def evaluate_message(self, db: Session, user_message: Message):
        """Evaluate a user message and extract facts."""
        # Get the AI response (next message in session)
        from app.models.message import Message as MessageModel
        messages = db.query(MessageModel).filter(
            MessageModel.session_id == user_message.session_id
        ).order_by(MessageModel.timestamp).all()

        # Find AI response after user message
        user_idx = None
        ai_response = None
        for i, msg in enumerate(messages):
            if msg.id == user_message.id:
                user_idx = i
            elif user_idx is not None and msg.role == "assistant":
                ai_response = msg
                break

        if not ai_response:
            return

        # Extract facts using LLM
        facts = self.llm_service.extract_facts(user_message.content, ai_response.content)

        # Store facts
        prompt_facts = PromptFacts(
            message_id=user_message.id,
            is_helpful=facts.get("is_helpful", False),
            is_clear=facts.get("clear_task", False),
            is_accurate=facts.get("expected_outcome_present", False),
            is_complete=facts.get("context_sufficient", False),
            contains_code=facts.get("code_present", False),
            has_examples=False,
        )
        db.add(prompt_facts)
        db.commit()

        # Update session scores
        self.update_session_scores(db, user_message.session_id)

    def update_session_scores(self, db: Session, session_id):
        """Calculate and update session scores based on messages."""
        from app.models.message import Message as MessageModel
        messages = db.query(MessageModel).filter(
            MessageModel.session_id == session_id,
            MessageModel.role == "user"
        ).all()

        # Count facts
        facts_list = []
        for msg in messages:
            fact = db.query(PromptFacts).filter(PromptFacts.message_id == msg.id).first()
            if fact:
                facts_list.append(fact)

        if not facts_list:
            return

        # Calculate average scores (0-100)
        clear_count = sum(1 for f in facts_list if f.is_clear)
        complete_count = sum(1 for f in facts_list if f.is_complete)
        helpful_count = sum(1 for f in facts_list if f.is_helpful)

        clarity_score = int((clear_count / len(facts_list)) * 100) if facts_list else 0
        completeness_score = int((complete_count / len(facts_list)) * 100) if facts_list else 0
        helpfulness_score = int((helpful_count / len(facts_list)) * 100) if facts_list else 0
        accuracy_score = int(
            (sum(1 for f in facts_list if f.is_accurate) / len(facts_list)) * 100
        ) if facts_list else 0

        # Calculate overall score (average of all dimensions)
        overall_score = int(
            (clarity_score + completeness_score + helpfulness_score + accuracy_score) / 4
        )

        # Update or create session scores
        scores = db.query(SessionScores).filter(SessionScores.session_id == session_id).first()
        if not scores:
            scores = SessionScores(session_id=session_id)
            db.add(scores)

        scores.clarity_score = clarity_score
        scores.completeness_score = completeness_score
        scores.helpfulness_score = helpfulness_score
        scores.accuracy_score = accuracy_score
        scores.relevance_score = 50  # Placeholder
        scores.engagement_score = 50  # Placeholder
        scores.efficiency_score = 50  # Placeholder
        scores.overall_score = overall_score

        db.commit()
