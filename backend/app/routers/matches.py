from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from uuid import UUID
from datetime import datetime
from ..database import get_db
from ..models import Match, Division, User, Score, Dispute, Ranking, MatchStatus, DisputeStatus
from ..schemas import (
    MatchRequestCreate, MatchResponse, MatchUpdate, MatchCancel, MatchDetail,
    ScoreSubmission, DisputeCreate, DisputeUpdate, DisputeResponse, ScoreResponse
)
from ..auth import get_current_user, get_current_admin_user
from ..services.ranking import update_player_ranking

router = APIRouter(prefix="/matches", tags=["matches"])

@router.post("/request", response_model=MatchDetail)
def request_match(
    match_request: MatchRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Request a match with another player."""
    # Verify division exists and user is in it
    division = db.query(Division).filter(Division.id == match_request.division_id).first()
    if not division:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Division not found"
        )
    
    # Verify target player exists
    player2 = db.query(User).filter(User.id == match_request.player2_id).first()
    if not player2:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Player not found"
        )
    
    # Can't request match with yourself
    if current_user.id == match_request.player2_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot request match with yourself"
        )
    
    # Check if there's already a pending match between these players
    existing_match = db.query(Match).filter(
        and_(
            Match.division_id == match_request.division_id,
            or_(
                and_(Match.player1_id == current_user.id, Match.player2_id == match_request.player2_id),
                and_(Match.player1_id == match_request.player2_id, Match.player2_id == current_user.id)
            ),
            Match.status.in_([MatchStatus.REQUESTED, MatchStatus.ACCEPTED, MatchStatus.SCHEDULED])
        )
    ).first()
    
    if existing_match:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="There is already a pending match between these players"
        )
    
    # Create match request
    match = Match(
        division_id=match_request.division_id,
        player1_id=current_user.id,
        player2_id=match_request.player2_id,
        match_type=match_request.match_type,
        proposed_date=match_request.proposed_date,
        location_address=match_request.location_address,
        location_notes=match_request.location_notes,
        status=MatchStatus.REQUESTED
    )
    
    db.add(match)
    db.commit()
    db.refresh(match)
    
    # Return detailed match info
    return MatchDetail(
        id=match.id,
        division_id=match.division_id,
        player1_id=match.player1_id,
        player2_id=match.player2_id,
        player1_name=current_user.name,
        player2_name=player2.name,
        match_type=match.match_type,
        proposed_date=match.proposed_date,
        scheduled_date=match.scheduled_date,
        location_address=match.location_address,
        location_notes=match.location_notes,
        status=match.status,
        winner_id=match.winner_id,
        score=match.score,
        created_at=match.created_at,
        accepted_at=match.accepted_at,
        completed_at=match.completed_at,
        cancelled_at=match.cancelled_at,
        cancelled_by_id=match.cancelled_by_id,
        cancellation_reason=match.cancellation_reason
    )

@router.post("/{match_id}/respond", response_model=MatchDetail)
def respond_to_match(
    match_id: UUID,
    response: MatchResponse,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Accept or reject a match request."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    # Only player2 can respond to the request
    if match.player2_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the requested player can respond to this match"
        )
    
    # Can only respond to requested matches
    if match.status != MatchStatus.REQUESTED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only respond to requested matches"
        )
    
    if response.accept:
        match.status = MatchStatus.ACCEPTED
        match.accepted_at = datetime.utcnow()
        
        # Update match details if provided
        if response.scheduled_date:
            match.scheduled_date = response.scheduled_date
        elif match.proposed_date:
            match.scheduled_date = match.proposed_date
            
        if response.location_address:
            match.location_address = response.location_address
        if response.location_notes:
            match.location_notes = response.location_notes
            
        # If we have both date and location, mark as scheduled
        if match.scheduled_date and match.location_address:
            match.status = MatchStatus.SCHEDULED
    else:
        match.status = MatchStatus.REJECTED
    
    db.commit()
    db.refresh(match)
    
    # Get player names for response
    player1 = db.query(User).filter(User.id == match.player1_id).first()
    player2 = db.query(User).filter(User.id == match.player2_id).first()
    
    return MatchDetail(
        id=match.id,
        division_id=match.division_id,
        player1_id=match.player1_id,
        player2_id=match.player2_id,
        player1_name=player1.name,
        player2_name=player2.name,
        match_type=match.match_type,
        proposed_date=match.proposed_date,
        scheduled_date=match.scheduled_date,
        location_address=match.location_address,
        location_notes=match.location_notes,
        status=match.status,
        winner_id=match.winner_id,
        score=match.score,
        created_at=match.created_at,
        accepted_at=match.accepted_at,
        completed_at=match.completed_at,
        cancelled_at=match.cancelled_at,
        cancelled_by_id=match.cancelled_by_id,
        cancellation_reason=match.cancellation_reason
    )

@router.put("/{match_id}", response_model=MatchDetail)
def update_match(
    match_id: UUID,
    update_data: MatchUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update match details (both players can update)."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    # Only players in the match can update it
    if current_user.id not in [match.player1_id, match.player2_id]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only players in this match can update it"
        )
    
    # Can only update accepted or scheduled matches
    if match.status not in [MatchStatus.ACCEPTED, MatchStatus.SCHEDULED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only update accepted or scheduled matches"
        )
    
    # Update fields
    if update_data.scheduled_date is not None:
        match.scheduled_date = update_data.scheduled_date
    if update_data.location_address is not None:
        match.location_address = update_data.location_address
    if update_data.location_notes is not None:
        match.location_notes = update_data.location_notes
    
    # Update status to scheduled if we have both date and location
    if match.scheduled_date and match.location_address and match.status == MatchStatus.ACCEPTED:
        match.status = MatchStatus.SCHEDULED
    
    db.commit()
    db.refresh(match)
    
    # Get player names for response
    player1 = db.query(User).filter(User.id == match.player1_id).first()
    player2 = db.query(User).filter(User.id == match.player2_id).first()
    
    return MatchDetail(
        id=match.id,
        division_id=match.division_id,
        player1_id=match.player1_id,
        player2_id=match.player2_id,
        player1_name=player1.name,
        player2_name=player2.name,
        match_type=match.match_type,
        proposed_date=match.proposed_date,
        scheduled_date=match.scheduled_date,
        location_address=match.location_address,
        location_notes=match.location_notes,
        status=match.status,
        winner_id=match.winner_id,
        score=match.score,
        created_at=match.created_at,
        accepted_at=match.accepted_at,
        completed_at=match.completed_at,
        cancelled_at=match.cancelled_at,
        cancelled_by_id=match.cancelled_by_id,
        cancellation_reason=match.cancellation_reason
    )

@router.post("/{match_id}/cancel", response_model=MatchDetail)
def cancel_match(
    match_id: UUID,
    cancel_data: MatchCancel,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cancel a match."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    # Only players in the match can cancel it
    if current_user.id not in [match.player1_id, match.player2_id]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only players in this match can cancel it"
        )
    
    # Can't cancel completed matches
    if match.status == MatchStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel completed matches"
        )
    
    # Can't cancel already cancelled matches
    if match.status == MatchStatus.CANCELLED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Match is already cancelled"
        )
    
    match.status = MatchStatus.CANCELLED
    match.cancelled_at = datetime.utcnow()
    match.cancelled_by_id = current_user.id
    match.cancellation_reason = cancel_data.reason
    
    db.commit()
    db.refresh(match)
    
    # Get player names for response
    player1 = db.query(User).filter(User.id == match.player1_id).first()
    player2 = db.query(User).filter(User.id == match.player2_id).first()
    
    return MatchDetail(
        id=match.id,
        division_id=match.division_id,
        player1_id=match.player1_id,
        player2_id=match.player2_id,
        player1_name=player1.name,
        player2_name=player2.name,
        match_type=match.match_type,
        proposed_date=match.proposed_date,
        scheduled_date=match.scheduled_date,
        location_address=match.location_address,
        location_notes=match.location_notes,
        status=match.status,
        winner_id=match.winner_id,
        score=match.score,
        created_at=match.created_at,
        accepted_at=match.accepted_at,
        completed_at=match.completed_at,
        cancelled_at=match.cancelled_at,
        cancelled_by_id=match.cancelled_by_id,
        cancellation_reason=match.cancellation_reason
    )

@router.get("/user/matches", response_model=List[MatchDetail])
def get_user_matches(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all matches for the current user."""
    matches = db.query(Match).filter(
        or_(Match.player1_id == current_user.id, Match.player2_id == current_user.id)
    ).order_by(Match.created_at.desc()).all()
    
    result = []
    for match in matches:
        player1 = db.query(User).filter(User.id == match.player1_id).first()
        player2 = db.query(User).filter(User.id == match.player2_id).first()
        
        result.append(MatchDetail(
            id=match.id,
            division_id=match.division_id,
            player1_id=match.player1_id,
            player2_id=match.player2_id,
            player1_name=player1.name,
            player2_name=player2.name,
            match_type=match.match_type,
            proposed_date=match.proposed_date,
            scheduled_date=match.scheduled_date,
            location_address=match.location_address,
            location_notes=match.location_notes,
            status=match.status,
            winner_id=match.winner_id,
            score=match.score,
            created_at=match.created_at,
            accepted_at=match.accepted_at,
            completed_at=match.completed_at,
            cancelled_at=match.cancelled_at,
            cancelled_by_id=match.cancelled_by_id,
            cancellation_reason=match.cancellation_reason
        ))
    
    return result

@router.get("/divisions/{division_id}/matches", response_model=List[MatchDetail])
def get_division_matches(
    division_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all matches for a division."""
    matches = db.query(Match).filter(Match.division_id == division_id).order_by(Match.created_at.desc()).all()
    
    result = []
    for match in matches:
        player1 = db.query(User).filter(User.id == match.player1_id).first()
        player2 = db.query(User).filter(User.id == match.player2_id).first()
        
        result.append(MatchDetail(
            id=match.id,
            division_id=match.division_id,
            player1_id=match.player1_id,
            player2_id=match.player2_id,
            player1_name=player1.name,
            player2_name=player2.name,
            match_type=match.match_type,
            proposed_date=match.proposed_date,
            scheduled_date=match.scheduled_date,
            location_address=match.location_address,
            location_notes=match.location_notes,
            status=match.status,
            winner_id=match.winner_id,
            score=match.score,
            created_at=match.created_at,
            accepted_at=match.accepted_at,
            completed_at=match.completed_at,
            cancelled_at=match.cancelled_at,
            cancelled_by_id=match.cancelled_by_id,
            cancellation_reason=match.cancellation_reason
        ))
    
    return result

@router.post("/{match_id}/score", response_model=MatchDetail)
def submit_match_score(
    match_id: UUID,
    score_data: ScoreSubmission,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit a score for a match."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    # Only players in the match can submit scores
    if current_user.id not in [match.player1_id, match.player2_id]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only players in this match can submit scores"
        )
    
    # Can only submit scores for scheduled matches
    if match.status != MatchStatus.SCHEDULED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only submit scores for scheduled matches"
        )
    
    # Create score record
    score = Score(
        match_id=match.id,
        reporter_id=current_user.id,
        score_string=score_data.score_string
    )
    db.add(score)
    
    # Update match
    match.score = score_data.score_string
    match.status = MatchStatus.COMPLETED
    match.completed_at = datetime.utcnow()
    
    # TODO: Parse score to determine winner
    # For now, this would need to be implemented based on tennis scoring rules
    
    db.commit()
    db.refresh(match)
    
    # Get player names for response
    player1 = db.query(User).filter(User.id == match.player1_id).first()
    player2 = db.query(User).filter(User.id == match.player2_id).first()
    
    return MatchDetail(
        id=match.id,
        division_id=match.division_id,
        player1_id=match.player1_id,
        player2_id=match.player2_id,
        player1_name=player1.name,
        player2_name=player2.name,
        match_type=match.match_type,
        proposed_date=match.proposed_date,
        scheduled_date=match.scheduled_date,
        location_address=match.location_address,
        location_notes=match.location_notes,
        status=match.status,
        winner_id=match.winner_id,
        score=match.score,
        created_at=match.created_at,
        accepted_at=match.accepted_at,
        completed_at=match.completed_at,
        cancelled_at=match.cancelled_at,
        cancelled_by_id=match.cancelled_by_id,
        cancellation_reason=match.cancellation_reason
    )