from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from uuid import UUID
from datetime import datetime
from ..database import get_db
from ..models import Match, Division, User, Score, Dispute, Ranking, MatchStatus, DisputeStatus
from ..schemas import (
    MatchCreate, MatchUpdate, MatchResponse, ScoreSubmission,
    DisputeCreate, DisputeUpdate, DisputeResponse, ScoreResponse
)
from ..auth import get_current_user, get_current_admin_user
from ..services.ranking import update_player_ranking

router = APIRouter(prefix="/matches", tags=["matches"])

@router.get("/divisions/{division_id}/matches", response_model=List[MatchResponse])
def get_division_matches(division_id: UUID, db: Session = Depends(get_db)):
    """Get all matches for a division."""
    matches = db.query(Match).filter(Match.division_id == division_id).all()
    return matches

@router.get("/{match_id}", response_model=MatchResponse)
def get_match(match_id: UUID, db: Session = Depends(get_db)):
    """Get a specific match by ID."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    return match

@router.post("/", response_model=MatchResponse)
def create_match(
    match_data: MatchCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new match."""
    # Verify division exists
    division = db.query(Division).filter(Division.id == match_data.division_id).first()
    if not division:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Division not found"
        )
    
    # Verify both players exist and are in the division
    player1 = db.query(User).filter(User.id == match_data.player1_id).first()
    player2 = db.query(User).filter(User.id == match_data.player2_id).first()
    
    if not player1 or not player2:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or both players not found"
        )
    
    # Check if players are in the division
    player1_ranking = db.query(Ranking).filter(
        and_(Ranking.division_id == match_data.division_id, Ranking.player_id == match_data.player1_id)
    ).first()
    player2_ranking = db.query(Ranking).filter(
        and_(Ranking.division_id == match_data.division_id, Ranking.player_id == match_data.player2_id)
    ).first()
    
    if not player1_ranking or not player2_ranking:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Both players must be registered in this division"
        )
    
    # Check if players have already played twice this season (non-playoff matches)
    existing_matches = db.query(Match).filter(
        and_(
            Match.division_id == match_data.division_id,
            Match.is_playoff == False,
            or_(
                and_(Match.player1_id == match_data.player1_id, Match.player2_id == match_data.player2_id),
                and_(Match.player1_id == match_data.player2_id, Match.player2_id == match_data.player1_id)
            )
        )
    ).count()
    
    if existing_matches >= 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Players can only face each other twice per season"
        )
    
    # Verify current user is one of the players
    if current_user.id not in [match_data.player1_id, match_data.player2_id]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only create matches you're participating in"
        )
    
    db_match = Match(**match_data.dict())
    db.add(db_match)
    db.commit()
    db.refresh(db_match)
    return db_match

@router.post("/{match_id}/score", response_model=ScoreResponse)
def submit_score(
    match_id: UUID,
    score_data: ScoreSubmission,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit a match score."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    # Verify current user is one of the players
    if current_user.id not in [match.player1_id, match.player2_id]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only match participants can submit scores"
        )
    
    # Verify match is not already completed
    if match.status == MatchStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Match is already completed"
        )
    
    # Verify winner is one of the players
    if score_data.winner_id not in [match.player1_id, match.player2_id]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Winner must be one of the match participants"
        )
    
    # Create score record
    score = Score(
        match_id=match_id,
        reporter_id=current_user.id,
        score_string=score_data.score_string
    )
    db.add(score)
    
    # Update match
    match.status = MatchStatus.COMPLETED
    match.winner_id = score_data.winner_id
    match.score = score_data.score_string
    match.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(score)
    
    # Update player rankings
    update_player_ranking(db, match.player1_id, match.division_id)
    update_player_ranking(db, match.player2_id, match.division_id)
    
    return score

@router.post("/{match_id}/dispute", response_model=DisputeResponse)
def create_dispute(
    match_id: UUID,
    dispute_data: DisputeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """File a dispute for a match."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    # Verify current user is one of the players
    if current_user.id not in [match.player1_id, match.player2_id]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only match participants can file disputes"
        )
    
    # Check if match is completed
    if match.status != MatchStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only dispute completed matches"
        )
    
    # Check if dispute already exists
    existing_dispute = db.query(Dispute).filter(
        and_(Dispute.match_id == match_id, Dispute.status == DisputeStatus.OPEN)
    ).first()
    if existing_dispute:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An open dispute already exists for this match"
        )
    
    # Create dispute
    dispute = Dispute(
        match_id=match_id,
        disputing_player_id=current_user.id,
        reason=dispute_data.reason
    )
    db.add(dispute)
    
    # Update match status
    match.status = MatchStatus.DISPUTED
    
    db.commit()
    db.refresh(dispute)
    return dispute

@router.patch("/{match_id}/status", response_model=MatchResponse)
def update_match_status(
    match_id: UUID,
    match_data: MatchUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Update match status (admin only)."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    update_data = match_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(match, field, value)
    
    db.commit()
    db.refresh(match)
    return match

@router.get("/disputes/{dispute_id}", response_model=DisputeResponse)
def get_dispute(dispute_id: UUID, db: Session = Depends(get_db)):
    """Get a specific dispute by ID."""
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dispute not found"
        )
    return dispute

@router.patch("/disputes/{dispute_id}", response_model=DisputeResponse)
def resolve_dispute(
    dispute_id: UUID,
    dispute_data: DisputeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Resolve a dispute (admin only)."""
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dispute not found"
        )
    
    # Update dispute
    dispute.status = dispute_data.status
    if dispute_data.admin_notes:
        dispute.admin_notes = dispute_data.admin_notes
    
    if dispute_data.status in [DisputeStatus.RESOLVED, DisputeStatus.REJECTED]:
        dispute.resolved_at = datetime.utcnow()
        
        # Update match status back to completed if dispute is resolved/rejected
        match = db.query(Match).filter(Match.id == dispute.match_id).first()
        if match:
            match.status = MatchStatus.COMPLETED
    
    db.commit()
    db.refresh(dispute)
    return dispute

@router.get("/user/matches", response_model=List[MatchResponse])
def get_user_matches(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all matches for the current user."""
    matches = db.query(Match).filter(
        or_(Match.player1_id == current_user.id, Match.player2_id == current_user.id)
    ).all()
    return matches
