"""
Pydantic schemas for API request/response validation.
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from uuid import UUID


# Auth Schemas
class UserRegister(BaseModel):
    email: EmailStr
    name: str
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    name: str
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# Project Schemas
class ProjectCreate(BaseModel):
    role: str
    project_description: str


class ProjectResponse(BaseModel):
    id: UUID
    user_id: UUID
    role: str
    project_description: str
    created_at: datetime

    class Config:
        from_attributes = True


# Session Schemas
class SessionCreate(BaseModel):
    project_id: UUID


class SessionResponse(BaseModel):
    id: UUID
    project_id: UUID
    started_at: datetime
    ended_at: Optional[datetime]
    is_active: bool

    class Config:
        from_attributes = True


# Message Schemas
class MessageCreate(BaseModel):
    content: str


class MessageResponse(BaseModel):
    id: UUID
    session_id: UUID
    role: str
    content: str
    timestamp: datetime

    class Config:
        from_attributes = True


# Score Schemas
class ScoresResponse(BaseModel):
    prompt_quality: Optional[int]
    context_attachment: Optional[int]
    relevance: Optional[int]
    decomposition: Optional[int]
    redundancy: Optional[int]
    clarification: Optional[int]
    verification: Optional[int]
    over_reliance: Optional[int]
    overall_score: Optional[int]

    class Config:
        from_attributes = True


class DashboardOverview(BaseModel):
    overall_score: Optional[int]
    total_sessions: int
    total_prompts: int
    weekly_improvement: Optional[float]
