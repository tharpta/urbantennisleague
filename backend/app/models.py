from sqlalchemy import Column, String, Float, Integer, DateTime, Text, ForeignKey, Enum, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

Base = declarative_base()

class SkillLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "med"
    HIGH = "high"

class MatchType(str, enum.Enum):
    SINGLES = "singles"
    DOUBLES = "doubles"

class MatchStatus(str, enum.Enum):
    REQUESTED = "requested"      # Player 1 requested match with Player 2
    ACCEPTED = "accepted"        # Player 2 accepted the match request
    SCHEDULED = "scheduled"      # Match is confirmed and scheduled
    COMPLETED = "completed"      # Match has been played and scored
    CANCELLED = "cancelled"      # Match was cancelled by either player
    REJECTED = "rejected"        # Player 2 rejected the match request
    DISPUTED = "disputed"        # Score is being disputed

class DisputeStatus(str, enum.Enum):
    OPEN = "open"
    RESOLVED = "resolved"
    REJECTED = "rejected"

class PaymentStatus(str, enum.Enum):
    PAID = "paid"
    REFUNDED = "refunded"

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    ntrp_rating = Column(Float, default=3.0)
    skill_level = Column(Enum(SkillLevel), default=SkillLevel.MEDIUM)
    city = Column(String)
    profile_picture_url = Column(String)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    player1_matches = relationship("Match", foreign_keys="Match.player1_id", back_populates="player1")
    player2_matches = relationship("Match", foreign_keys="Match.player2_id", back_populates="player2")
    won_matches = relationship("Match", foreign_keys="Match.winner_id", back_populates="winner")
    cancelled_matches = relationship("Match", foreign_keys="Match.cancelled_by_id", back_populates="cancelled_by")
    won_matches = relationship("Match", foreign_keys="Match.winner_id", back_populates="winner")
    scores_reported = relationship("Score", back_populates="reporter")
    disputes_filed = relationship("Dispute", back_populates="disputing_player")
    rankings = relationship("Ranking", back_populates="player")
    payments = relationship("Payment", back_populates="user")

class League(Base):
    __tablename__ = "leagues"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(Text)
    city = Column(String, nullable=False)
    season_start = Column(DateTime(timezone=True))
    season_end = Column(DateTime(timezone=True))
    registration_deadline = Column(DateTime(timezone=True))
    max_players_per_division = Column(Integer, default=16)
    registration_fee = Column(Float, default=50.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    divisions = relationship("Division", back_populates="league")
    payments = relationship("Payment", back_populates="league")

class Division(Base):
    __tablename__ = "divisions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    league_id = Column(UUID(as_uuid=True), ForeignKey("leagues.id"), nullable=False)
    name = Column(String, nullable=False)
    min_rating = Column(Float, default=1.0)
    max_rating = Column(Float, default=7.0)
    max_players = Column(Integer, default=20)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    league = relationship("League", back_populates="divisions")
    matches = relationship("Match", back_populates="division")
    rankings = relationship("Ranking", back_populates="division")

class Match(Base):
    __tablename__ = "matches"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    division_id = Column(UUID(as_uuid=True), ForeignKey("divisions.id"), nullable=False)
    player1_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)  # Requester
    player2_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)  # Requested player
    match_type = Column(Enum(MatchType), default=MatchType.SINGLES)
    proposed_date = Column(DateTime(timezone=True))  # Date proposed by player1
    scheduled_date = Column(DateTime(timezone=True))  # Final agreed date
    location_address = Column(String)  # Address where match will be played
    location_notes = Column(Text)  # Additional location details
    status = Column(Enum(MatchStatus), default=MatchStatus.REQUESTED)
    winner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    score = Column(Text)
    is_playoff = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    accepted_at = Column(DateTime(timezone=True))  # When player2 accepted
    completed_at = Column(DateTime(timezone=True))
    cancelled_at = Column(DateTime(timezone=True))
    cancelled_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))  # Who cancelled
    cancellation_reason = Column(Text)
    
    # Relationships
    division = relationship("Division", back_populates="matches")
    player1 = relationship("User", foreign_keys=[player1_id], back_populates="player1_matches")
    player2 = relationship("User", foreign_keys=[player2_id], back_populates="player2_matches")
    winner = relationship("User", foreign_keys=[winner_id], back_populates="won_matches")
    cancelled_by = relationship("User", foreign_keys=[cancelled_by_id], back_populates="cancelled_matches")
    scores = relationship("Score", back_populates="match")
    disputes = relationship("Dispute", back_populates="match")

class Score(Base):
    __tablename__ = "scores"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    match_id = Column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=False)
    reporter_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    score_string = Column(Text, nullable=False)
    reported_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    match = relationship("Match", back_populates="scores")
    reporter = relationship("User", back_populates="scores_reported")

class Dispute(Base):
    __tablename__ = "disputes"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    match_id = Column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=False)
    disputing_player_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    reason = Column(Text, nullable=False)
    status = Column(Enum(DisputeStatus), default=DisputeStatus.OPEN)
    admin_notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True))
    
    # Relationships
    match = relationship("Match", back_populates="disputes")
    disputing_player = relationship("User", back_populates="disputes_filed")

class Ranking(Base):
    __tablename__ = "rankings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    division_id = Column(UUID(as_uuid=True), ForeignKey("divisions.id"), nullable=False)
    player_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    rank = Column(Integer)
    points = Column(Float, default=0.0)
    wins = Column(Integer, default=0)
    losses = Column(Integer, default=0)
    sets_won = Column(Integer, default=0)
    sets_lost = Column(Integer, default=0)
    games_won = Column(Integer, default=0)
    games_lost = Column(Integer, default=0)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    division = relationship("Division", back_populates="rankings")
    player = relationship("User", back_populates="rankings")

class Payment(Base):
    __tablename__ = "payments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    league_id = Column(UUID(as_uuid=True), ForeignKey("leagues.id"), nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(Enum(PaymentStatus), default=PaymentStatus.PAID)
    stripe_session_id = Column(String)
    stripe_payment_intent_id = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="payments")
    league = relationship("League", back_populates="payments")

class Court(Base):
    __tablename__ = "courts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    address = Column(String, nullable=False)
    city = Column(String, nullable=False)
    latitude = Column(Float)
    longitude = Column(Float)
    surface_type = Column(String)  # hard, clay, grass
    num_courts = Column(Integer, default=1)
    is_public = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
