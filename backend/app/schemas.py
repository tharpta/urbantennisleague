from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from .models import SkillLevel, MatchType, MatchStatus, DisputeStatus, PaymentStatus

# User Schemas
class UserBase(BaseModel):
    name: str
    email: EmailStr
    city: Optional[str] = None
    skill_level: SkillLevel = SkillLevel.MEDIUM

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    city: Optional[str] = None
    skill_level: Optional[SkillLevel] = None
    profile_picture_url: Optional[str] = None

class UserResponse(UserBase):
    id: UUID
    ntrp_rating: float
    profile_picture_url: Optional[str] = None
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True

class UserStats(BaseModel):
    wins: int
    losses: int
    sets_won: int
    sets_lost: int
    games_won: int
    games_lost: int
    current_rating: float

# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# League Schemas
class LeagueBase(BaseModel):
    name: str
    description: Optional[str] = None
    city: str
    registration_fee: float = 50.0

class LeagueCreate(LeagueBase):
    season_start: datetime
    season_end: datetime
    registration_deadline: Optional[datetime] = None
    max_players_per_division: int = 16

class LeagueUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    season_start: Optional[datetime] = None
    season_end: Optional[datetime] = None
    registration_deadline: Optional[datetime] = None
    max_players_per_division: Optional[int] = None
    registration_fee: Optional[float] = None
    is_active: Optional[bool] = None

class LeagueResponse(LeagueBase):
    id: UUID
    season_start: datetime
    season_end: datetime
    registration_deadline: Optional[datetime] = None
    max_players_per_division: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Division Schemas
class DivisionBase(BaseModel):
    name: str
    min_rating: float = 1.0
    max_rating: float = 7.0
    max_players: int = 20

class DivisionCreate(DivisionBase):
    league_id: UUID

class DivisionUpdate(BaseModel):
    name: Optional[str] = None
    min_rating: Optional[float] = None
    max_rating: Optional[float] = None
    max_players: Optional[int] = None

class DivisionResponse(DivisionBase):
    id: UUID
    league_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True

# Match Schemas
class MatchRequestCreate(BaseModel):
    division_id: UUID
    player2_id: UUID  # Who you want to play against
    match_type: MatchType = MatchType.SINGLES
    proposed_date: Optional[datetime] = None
    location_address: Optional[str] = None
    location_notes: Optional[str] = None

class MatchResponse(BaseModel):
    accept: bool  # True to accept, False to reject
    scheduled_date: Optional[datetime] = None  # Can propose different date
    location_address: Optional[str] = None
    location_notes: Optional[str] = None

class MatchUpdate(BaseModel):
    scheduled_date: Optional[datetime] = None
    location_address: Optional[str] = None
    location_notes: Optional[str] = None

class MatchCancel(BaseModel):
    reason: Optional[str] = None

class ScoreSubmission(BaseModel):
    score_string: str

class MatchDetail(BaseModel):
    id: UUID
    division_id: UUID
    player1_id: UUID
    player2_id: UUID
    player1_name: str
    player2_name: str
    match_type: MatchType
    proposed_date: Optional[datetime] = None
    scheduled_date: Optional[datetime] = None
    location_address: Optional[str] = None
    location_notes: Optional[str] = None
    status: MatchStatus
    winner_id: Optional[UUID] = None
    score: Optional[str] = None
    created_at: datetime
    accepted_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    cancelled_by_id: Optional[UUID] = None
    cancellation_reason: Optional[str] = None

    class Config:
        from_attributes = True

# Score Schemas
class ScoreResponse(BaseModel):
    id: UUID
    match_id: UUID
    reporter_id: UUID
    score_string: str
    reported_at: datetime

    class Config:
        from_attributes = True

# Dispute Schemas
class DisputeCreate(BaseModel):
    match_id: UUID
    reason: str

class DisputeUpdate(BaseModel):
    status: DisputeStatus
    admin_notes: Optional[str] = None

class DisputeResponse(BaseModel):
    id: UUID
    match_id: UUID
    disputing_player_id: UUID
    reason: str
    status: DisputeStatus
    admin_notes: Optional[str] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Ranking Schemas
class RankingResponse(BaseModel):
    id: UUID
    division_id: UUID
    player_id: UUID
    rank: Optional[int] = None
    points: float
    wins: int
    losses: int
    sets_won: int
    sets_lost: int
    games_won: int
    games_lost: int
    updated_at: datetime
    player: UserResponse

    class Config:
        from_attributes = True

# Payment Schemas
class PaymentCreate(BaseModel):
    league_id: UUID
    amount: float

class PaymentResponse(BaseModel):
    id: UUID
    user_id: UUID
    league_id: UUID
    amount: float
    status: PaymentStatus
    stripe_session_id: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class StripeSessionResponse(BaseModel):
    session_id: str
    url: str

# Court Schemas
class CourtBase(BaseModel):
    name: str
    address: str
    city: str
    surface_type: Optional[str] = None
    num_courts: int = 1
    is_public: bool = True

class CourtCreate(CourtBase):
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class CourtResponse(CourtBase):
    id: UUID
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Notification Schemas
class NotificationCreate(BaseModel):
    user_id: UUID
    title: str
    message: str
    type: str  # match_scheduled, score_submitted, dispute_filed, etc.

class NotificationResponse(BaseModel):
    success: bool
    message: str
