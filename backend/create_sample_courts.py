#!/usr/bin/env python3
"""
Script to create sample courts for testing.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Court

def create_sample_courts():
    """Create sample courts."""
    db: Session = SessionLocal()
    
    try:
        courts_data = [
            {
                "name": "Golden Gate Park Tennis Courts",
                "address": "Golden Gate Park, San Francisco, CA",
                "city": "San Francisco",
                "latitude": 37.7694,
                "longitude": -122.4862,
                "surface_type": "Hard Court",
                "num_courts": 8,
                "is_public": True
            },
            {
                "name": "Dolores Park Tennis Courts", 
                "address": "Dolores Park, San Francisco, CA",
                "city": "San Francisco",
                "latitude": 37.7596,
                "longitude": -122.4269,
                "surface_type": "Hard Court",
                "num_courts": 4,
                "is_public": True
            },
            {
                "name": "Bay Club SF Tennis",
                "address": "150 Greenwich St, San Francisco, CA",
                "city": "San Francisco", 
                "latitude": 37.8014,
                "longitude": -122.4008,
                "surface_type": "Indoor Hard Court",
                "num_courts": 6,
                "is_public": False
            }
        ]
        
        for court_data in courts_data:
            existing = db.query(Court).filter(Court.name == court_data["name"]).first()
            if not existing:
                court = Court(**court_data)
                db.add(court)
        
        db.commit()
        print(f"Sample courts created successfully!")
        
    except Exception as e:
        print(f"Error creating courts: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_courts()