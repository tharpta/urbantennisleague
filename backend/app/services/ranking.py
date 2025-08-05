from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from uuid import UUID
from ..models import User, Match, Ranking, MatchStatus

def calculate_ntrp_rating(player_id: UUID, division_id: UUID, db: Session) -> float:
    """Calculate NTRP rating based on match results."""
    # Get player's current rating
    user = db.query(User).filter(User.id == player_id).first()
    if not user:
        return 3.0
    
    # Get completed matches for this player in this division
    matches = db.query(Match).filter(
        and_(
            Match.division_id == division_id,
            Match.status == MatchStatus.COMPLETED,
            Match.is_playoff == False,  # Only regular season matches for rating
            (Match.player1_id == player_id) | (Match.player2_id == player_id)
        )
    ).all()
    
    # If less than 3 matches, keep starting rating
    if len(matches) < 3:
        return user.ntrp_rating
    
    total_rating_change = 0.0
    
    for match in matches:
        # Determine if player won
        player_won = match.winner_id == player_id
        
        # Get opponent
        opponent_id = match.player2_id if match.player1_id == player_id else match.player1_id
        opponent = db.query(User).filter(User.id == opponent_id).first()
        if not opponent:
            continue
        
        # Calculate rating change based on opponent strength
        rating_diff = opponent.ntrp_rating - user.ntrp_rating
        
        if player_won:
            # Won against stronger opponent = bigger gain
            if rating_diff > 0:
                rating_change = 0.1 + (rating_diff * 0.05)
            else:
                rating_change = 0.05
        else:
            # Lost to weaker opponent = bigger loss
            if rating_diff < 0:
                rating_change = -0.1 + (rating_diff * 0.05)
            else:
                rating_change = -0.05
        
        total_rating_change += rating_change
    
    # Apply rating change
    new_rating = user.ntrp_rating + total_rating_change
    
    # Clamp between 1.0 and 7.0
    return max(1.0, min(7.0, new_rating))

def parse_score_string(score_string: str) -> dict:
    """Parse score string to extract sets and games won/lost."""
    # Simple parser for scores like "6-4, 6-3" or "6-4, 3-6, 6-2"
    sets = score_string.split(',')
    sets_won = 0
    sets_lost = 0
    games_won = 0
    games_lost = 0
    
    for set_score in sets:
        set_score = set_score.strip()
        if '-' in set_score:
            try:
                parts = set_score.split('-')
                if len(parts) == 2:
                    games1 = int(parts[0])
                    games2 = int(parts[1])
                    
                    if games1 > games2:
                        sets_won += 1
                        games_won += games1
                        games_lost += games2
                    else:
                        sets_lost += 1
                        games_won += games1
                        games_lost += games2
            except ValueError:
                continue
    
    return {
        'sets_won': sets_won,
        'sets_lost': sets_lost,
        'games_won': games_won,
        'games_lost': games_lost
    }

def update_player_ranking(db: Session, player_id: UUID, division_id: UUID):
    """Update a player's ranking statistics and NTRP rating."""
    # Get or create ranking record
    ranking = db.query(Ranking).filter(
        and_(Ranking.player_id == player_id, Ranking.division_id == division_id)
    ).first()
    
    if not ranking:
        ranking = Ranking(player_id=player_id, division_id=division_id)
        db.add(ranking)
    
    # Get all completed matches for this player in this division
    matches = db.query(Match).filter(
        and_(
            Match.division_id == division_id,
            Match.status == MatchStatus.COMPLETED,
            (Match.player1_id == player_id) | (Match.player2_id == player_id)
        )
    ).all()
    
    # Reset counters
    wins = 0
    losses = 0
    total_sets_won = 0
    total_sets_lost = 0
    total_games_won = 0
    total_games_lost = 0
    
    for match in matches:
        # Check if player won
        if match.winner_id == player_id:
            wins += 1
        else:
            losses += 1
        
        # Parse score for sets/games
        if match.score:
            score_data = parse_score_string(match.score)
            
            # If this player won the match, they get the sets/games as reported
            if match.winner_id == player_id:
                total_sets_won += score_data['sets_won']
                total_sets_lost += score_data['sets_lost']
                total_games_won += score_data['games_won']
                total_games_lost += score_data['games_lost']
            else:
                # If they lost, flip the sets/games
                total_sets_won += score_data['sets_lost']
                total_sets_lost += score_data['sets_won']
                total_games_won += score_data['games_lost']
                total_games_lost += score_data['games_won']
    
    # Update ranking record
    ranking.wins = wins
    ranking.losses = losses
    ranking.sets_won = total_sets_won
    ranking.sets_lost = total_sets_lost
    ranking.games_won = total_games_won
    ranking.games_lost = total_games_lost
    
    # Calculate points (simple system: 2 points per win, 1 point per set won)
    ranking.points = (wins * 2) + total_sets_won
    
    # Update NTRP rating
    new_rating = calculate_ntrp_rating(player_id, division_id, db)
    user = db.query(User).filter(User.id == player_id).first()
    if user:
        user.ntrp_rating = new_rating
    
    db.commit()

def calculate_division_rankings(db: Session, division_id: UUID):
    """Calculate and update rankings for all players in a division."""
    rankings = db.query(Ranking).filter(Ranking.division_id == division_id).all()
    
    # Sort by wins (desc), then head-to-head, then set win %, then games won %
    def ranking_key(ranking):
        set_win_pct = ranking.sets_won / max(1, ranking.sets_won + ranking.sets_lost)
        games_win_pct = ranking.games_won / max(1, ranking.games_won + ranking.games_lost)
        return (-ranking.wins, -set_win_pct, -games_win_pct)
    
    sorted_rankings = sorted(rankings, key=ranking_key)
    
    # Update rank positions
    for i, ranking in enumerate(sorted_rankings):
        ranking.rank = i + 1
    
    db.commit()
    return sorted_rankings
