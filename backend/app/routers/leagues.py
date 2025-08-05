from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_
from uuid import UUID
from ..database import get_db
from ..models import League, Division, User, Ranking
from ..schemas import (
    LeagueCreate, LeagueUpdate, LeagueResponse,
    DivisionCreate, DivisionUpdate, DivisionResponse
)
from ..auth import get_current_user, get_current_admin_user

router = APIRouter(prefix="/leagues", tags=["leagues"])

@router.get("/", response_model=List[LeagueResponse])
def get_leagues(db: Session = Depends(get_db)):
    """Get all active leagues."""
    leagues = db.query(League).filter(League.is_active == True).all()
    return leagues

@router.get("/{league_id}", response_model=LeagueResponse)
def get_league(league_id: UUID, db: Session = Depends(get_db)):
    """Get a specific league by ID."""
    league = db.query(League).filter(League.id == league_id).first()
    if not league:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="League not found"
        )
    return league

@router.post("/", response_model=LeagueResponse)
def create_league(
    league_data: LeagueCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Create a new league (admin only)."""
    db_league = League(**league_data.dict())
    db.add(db_league)
    db.commit()
    db.refresh(db_league)
    return db_league

@router.put("/{league_id}", response_model=LeagueResponse)
def update_league(
    league_id: UUID,
    league_data: LeagueUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Update a league (admin only)."""
    league = db.query(League).filter(League.id == league_id).first()
    if not league:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="League not found"
        )
    
    update_data = league_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(league, field, value)
    
    db.commit()
    db.refresh(league)
    return league

@router.get("/{league_id}/divisions", response_model=List[DivisionResponse])
def get_league_divisions(league_id: UUID, db: Session = Depends(get_db)):
    """Get all divisions for a league."""
    # Verify league exists
    league = db.query(League).filter(League.id == league_id).first()
    if not league:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="League not found"
        )
    
    divisions = db.query(Division).filter(Division.league_id == league_id).all()
    return divisions

@router.post("/{league_id}/divisions", response_model=DivisionResponse)
def create_division(
    league_id: UUID,
    division_data: DivisionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Create a new division in a league (admin only)."""
    # Verify league exists
    league = db.query(League).filter(League.id == league_id).first()
    if not league:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="League not found"
        )
    
    # Override league_id to ensure consistency
    division_data.league_id = league_id
    db_division = Division(**division_data.dict())
    db.add(db_division)
    db.commit()
    db.refresh(db_division)
    return db_division

@router.put("/divisions/{division_id}", response_model=DivisionResponse)
def update_division(
    division_id: UUID,
    division_data: DivisionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Update a division (admin only)."""
    division = db.query(Division).filter(Division.id == division_id).first()
    if not division:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Division not found"
        )
    
    update_data = division_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(division, field, value)
    
    db.commit()
    db.refresh(division)
    return division

@router.post("/{league_id}/join")
def join_league(
    league_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Join a league (automatically assigns to appropriate division)."""
    # Verify league exists and is active
    league = db.query(League).filter(
        and_(League.id == league_id, League.is_active == True)
    ).first()
    if not league:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="League not found or inactive"
        )
    
    # Find appropriate division based on user's rating
    suitable_divisions = db.query(Division).filter(
        and_(
            Division.league_id == league_id,
            Division.min_rating <= current_user.ntrp_rating,
            Division.max_rating >= current_user.ntrp_rating
        )
    ).all()
    
    if not suitable_divisions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No suitable division found for your rating"
        )
    
    # Check if user is already in any division of this league
    existing_ranking = db.query(Ranking).join(Division).filter(
        and_(
            Division.league_id == league_id,
            Ranking.player_id == current_user.id
        )
    ).first()
    
    if existing_ranking:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already registered for this league"
        )
    
    # Find division with space (or create ranking in first suitable division)
    target_division = suitable_divisions[0]  # Simple assignment logic
    
    # Create ranking entry
    ranking = Ranking(
        division_id=target_division.id,
        player_id=current_user.id
    )
    db.add(ranking)
    db.commit()
    
    return {
        "message": "Successfully joined league",
        "league_id": league_id,
        "division_id": target_division.id,
        "division_name": target_division.name
    }
