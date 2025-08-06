#!/usr/bin/env python3
"""
Script to create a sample league for testing.
Run this from the backend directory: python create_sample_league.py
"""

import sys
import os
from datetime import datetime, timedelta
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import League, Division, User

def create_sample_league():
    """Create a sample league with divisions."""
    db: Session = SessionLocal()
    
    try:
        # Check if admin user exists
        admin_user = db.query(User).filter(User.is_admin == True).first()
        if not admin_user:
            print("No admin user found. Please run create_admin.py first.")
            return None
        
        # Check if league already exists
        existing_league = db.query(League).filter(League.name == "San Francisco Spring League 2025").first()
        if existing_league:
            print(f"Sample league already exists: {existing_league.name}")
            return existing_league
        
        # Create sample league
        start_date = datetime.now() + timedelta(days=7)  # Start next week
        end_date = start_date + timedelta(days=90)  # 3 month season
        
        league = League(
            name="San Francisco Spring League 2025",
            description="A competitive tennis league for players of all skill levels in San Francisco",
            city="San Francisco",
            season_start=start_date,
            season_end=end_date,
            registration_deadline=start_date - timedelta(days=3),
            max_players_per_division=16,
            registration_fee=75.0,
            is_active=True
        )
        
        db.add(league)
        db.commit()
        db.refresh(league)
        
        # Create divisions
        divisions_data = [
            {"name": "Beginner (2.5-3.0)", "min_rating": 2.5, "max_rating": 3.0},
            {"name": "Intermediate (3.0-3.5)", "min_rating": 3.0, "max_rating": 3.5},
            {"name": "Advanced (3.5-4.0)", "min_rating": 3.5, "max_rating": 4.0},
            {"name": "Expert (4.0+)", "min_rating": 4.0, "max_rating": 5.0}
        ]
        
        for div_data in divisions_data:
            division = Division(
                league_id=league.id,
                name=div_data["name"],
                min_rating=div_data["min_rating"],
                max_rating=div_data["max_rating"],
                max_players=16
            )
            db.add(division)
        
        db.commit()
        
        print(f"Sample league created successfully!")
        print(f"League: {league.name}")
        print(f"League ID: {league.id}")
        print(f"Season: {league.season_start.strftime('%Y-%m-%d')} to {league.season_end.strftime('%Y-%m-%d')}")
        print(f"Registration Fee: ${league.registration_fee}")
        print(f"Divisions created: {len(divisions_data)}")
        
        return league
        
    except Exception as e:
        print(f"Error creating sample league: {e}")
        db.rollback()
        return None
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_league()