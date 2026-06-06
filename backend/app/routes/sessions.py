"""
Session routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime, timezone

from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.session import Session as DBSession
from app.models.session_state import SessionState
from app.models.session_scores import SessionScores
from app.services import AuthService
from app.schemas import SessionCreate, SessionResponse

router = APIRouter()
auth_service = AuthService()


def get_current_user(authorization: str = Header(None), db: Session = Depends(get_db)):
    """Get current user from auth header."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header",
        )
    token = authorization.replace("Bearer ", "")
    return auth_service.get_current_user(token, db)


@router.get("/{project_id}", response_model=list[SessionResponse])
def list_sessions(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all sessions for a project."""
    # Verify project ownership
    project = (
        db.query(Project)
        .filter(Project.id == project_id, Project.user_id == current_user.id)
        .first()
    )
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    sessions = db.query(DBSession).filter(DBSession.project_id == project_id).all()
    return sessions


@router.post("/", response_model=SessionResponse)
def create_session(
    session: SessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new session."""
    # Verify project ownership
    project = (
        db.query(Project)
        .filter(Project.id == session.project_id, Project.user_id == current_user.id)
        .first()
    )
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    # Create session
    db_session = DBSession(project_id=session.project_id)
    db.add(db_session)
    db.commit()
    db.refresh(db_session)

    # Create session state
    session_state = SessionState(
        session_id=db_session.id,
        goal=f"Project: {project.project_description}",
        topics_json=[],
    )
    db.add(session_state)

    # Create session scores (initialized to None)
    session_scores = SessionScores(session_id=db_session.id)
    db.add(session_scores)
    db.commit()

    return SessionResponse.from_orm(db_session)


@router.get("/{session_id}", response_model=SessionResponse)
def get_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific session."""
    session = db.query(DBSession).filter(DBSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    # Verify user owns the project
    project = session.project
    if project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized")

    return SessionResponse.from_orm(session)


@router.put("/{session_id}")
def end_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """End a session."""
    session = db.query(DBSession).filter(DBSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    # Verify user owns the project
    if session.project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized")

    session.is_active = False
    session.ended_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(session)

    return SessionResponse.from_orm(session)
