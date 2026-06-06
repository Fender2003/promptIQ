"""
Score routes - retrieves and calculates evaluation scores.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from uuid import UUID

from app.database import get_db
from app.models.user import User
from app.models.session import Session as DBSession
from app.models.session_scores import SessionScores
from app.services import AuthService
from app.schemas import ScoresResponse, DashboardOverview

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


@router.get("/session/{session_id}", response_model=ScoresResponse)
def get_session_scores(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get scores for a session."""
    session = db.query(DBSession).filter(DBSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    if session.project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized")

    scores = db.query(SessionScores).filter(SessionScores.session_id == session_id).first()
    if not scores:
        return ScoresResponse()

    return ScoresResponse.from_orm(scores)


@router.get("/dashboard/overview", response_model=DashboardOverview)
def get_dashboard_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get dashboard overview for current user."""
    # Get all sessions for user's projects
    from sqlalchemy import func
    from app.models.project import Project
    from app.models.message import Message

    projects = db.query(Project).filter(Project.user_id == current_user.id).all()
    project_ids = [p.id for p in projects]

    if not project_ids:
        return DashboardOverview(
            overall_score=None,
            total_sessions=0,
            total_prompts=0,
            weekly_improvement=None,
        )

    total_sessions = db.query(func.count(DBSession.id)).filter(
        DBSession.project_id.in_(project_ids)
    ).scalar()

    total_prompts = db.query(func.count(Message.id)).join(
        DBSession, Message.session_id == DBSession.id
    ).filter(
        DBSession.project_id.in_(project_ids),
        Message.role == "user"
    ).scalar()

    # Calculate average overall score
    avg_score = db.query(func.avg(SessionScores.clarity_score)).join(
        DBSession, SessionScores.session_id == DBSession.id
    ).filter(
        DBSession.project_id.in_(project_ids)
    ).scalar()

    return DashboardOverview(
        overall_score=int(avg_score) if avg_score else None,
        total_sessions=total_sessions or 0,
        total_prompts=total_prompts or 0,
        weekly_improvement=None,
    )
