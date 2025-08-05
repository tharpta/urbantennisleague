from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID
from ..database import get_db
from ..models import Ranking, Division, User
from ..schemas import RankingResponse, UserStats
from ..auth import get_current_user
from ..services.ranking import calculate_division_rankings

router = APIRouter(prefix="/rankings", tags=["rankings"])

@router.get("/divisions/{division_id}", response_model=List[RankingResponse])
def get_division_rankings(division_id: UUID, db: Session = Depends(get_db)):
    """Get rankings for a division."""
    # Verify division exists
    division = db.query(Division).filter(Division.id == division_id).first()
    if not division:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Division not found"
        )
    
    # Recalculate rankings
    rankings = calculate_division_rankings(db, division_id)
    
    # Load player data for each ranking
    rankings_with_players = []
    for ranking in rankings:
        player = db.query(User).filter(User.id == ranking.player_id).first()
        if player:
            ranking_dict = {
                "id": ranking.id,
                "division_id": ranking.division_id,
                "player_id": ranking.player_id,
                "rank": ranking.rank,
                "points": ranking.points,
                "wins": ranking.wins,
                "losses": ranking.losses,
                "sets_won": ranking.sets_won,
                "sets_lost": ranking.sets_lost,
                "games_won": ranking.games_won,
                "games_lost": ranking.games_lost,
                "updated_at": ranking.updated_at,
                "player": {
                    "id": player.id,
                    "name": player.name,
                    "email": player.email,
                    "city": player.city,
                    "ntrp_rating": player.ntrp_rating,
                    "skill_level": player.skill_level,
                    "profile_picture_url": player.profile_picture_url,
                    "is_admin": player.is_admin,
                    "created_at": player.created_at
                }
            }
            rankings_with_players.append(ranking_dict)
    
    return rankings_with_players

@router.get("/user/stats", response_model=UserStats)
def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's overall stats across all divisions."""
    # Get all rankings for the user
    rankings = db.query(Ranking).filter(Ranking.player_id == current_user.id).all()
    
    total_wins = sum(r.wins for r in rankings)
    total_losses = sum(r.losses for r in rankings)
    total_sets_won = sum(r.sets_won for r in rankings)
    total_sets_lost = sum(r.sets_lost for r in rankings)
    total_games_won = sum(r.games_won for r in rankings)
    total_games_lost = sum(r.games_lost for r in rankings)
    
    return UserStats(
        wins=total_wins,
        losses=total_losses,
        sets_won=total_sets_won,
        sets_lost=total_sets_lost,
        games_won=total_games_won,
        games_lost=total_games_lost,
        current_rating=current_user.ntrp_rating
    )

@router.get("/user/{user_id}/stats", response_model=UserStats)
def get_player_stats(user_id: UUID, db: Session = Depends(get_db)):
    """Get stats for a specific player."""
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get all rankings for the user
    rankings = db.query(Ranking).filter(Ranking.player_id == user_id).all()
    
    total_wins = sum(r.wins for r in rankings)
    total_losses = sum(r.losses for r in rankings)
    total_sets_won = sum(r.sets_won for r in rankings)
    total_sets_lost = sum(r.sets_lost for r in rankings)
    total_games_won = sum(r.games_won for r in rankings)
    total_games_lost = sum(r.games_lost for r in rankings)
    
    return UserStats(
        wins=total_wins,
        losses=total_losses,
        sets_won=total_sets_won,
        sets_lost=total_sets_lost,
        games_won=total_games_won,
        games_lost=total_games_lost,
        current_rating=user.ntrp_rating
    )
