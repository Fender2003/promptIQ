"""
Message routes - handles chat messages and LLM interaction.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from uuid import UUID

from app.database import get_db
from app.models.user import User
from app.models.message import Message
from app.models.session import Session as DBSession
from app.services import AuthService
from app.services.llm_service import LLMService
from app.services.evaluator_service import EvaluatorService
from app.schemas import MessageCreate, MessageResponse

router = APIRouter()
auth_service = AuthService()
llm_service = LLMService()
evaluator_service = EvaluatorService()


def get_current_user(authorization: str = Header(None), db: Session = Depends(get_db)):
    """Get current user from auth header."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header",
        )
    token = authorization.replace("Bearer ", "")
    return auth_service.get_current_user(token, db)


@router.get("/{session_id}", response_model=list[MessageResponse])
def list_messages(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all messages in a session."""
    session = db.query(DBSession).filter(DBSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    if session.project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized")

    messages = db.query(Message).filter(Message.session_id == session_id).all()
    return messages


@router.post("/{session_id}", response_model=dict)
def send_message(
    session_id: UUID,
    message: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Send a message and get AI response."""
    # Verify session exists and user owns it
    session = db.query(DBSession).filter(DBSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    if session.project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized")

    # Store user message
    user_msg = Message(
        session_id=session_id,
        role="user",
        content=message.content,
    )
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)

    # Get AI response
    ai_response = llm_service.get_response(message.content)

    # Store AI message
    ai_msg = Message(
        session_id=session_id,
        role="assistant",
        content=ai_response,
    )
    db.add(ai_msg)
    db.commit()
    db.refresh(ai_msg)

    # Evaluate the user's prompt
    try:
        evaluator_service.evaluate_message(db, user_msg)
    except Exception as e:
        print(f"Evaluation error: {e}")

    return {
        "user_message": MessageResponse.from_orm(user_msg),
        "assistant_message": MessageResponse.from_orm(ai_msg),
    }
