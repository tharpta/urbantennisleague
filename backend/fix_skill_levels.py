#!/usr/bin/env python3
"""
Script to fix existing users with invalid skill levels.
Run this from the backend directory: python fix_skill_levels.py
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import User, SkillLevel

def fix_skill_levels():
    """Fix any users with invalid skill levels."""
    db: Session = SessionLocal()
    
    try:
        # Get all users
        users = db.query(User).all()
        
        print(f"Found {len(users)} users in database")
        
        fixed_count = 0
        for user in users:
            print(f"User: {user.email}, Current skill_level: {user.skill_level}")
            
            # Check if skill_level is invalid (not one of the enum values)
            if user.skill_level not in [SkillLevel.LOW, SkillLevel.MEDIUM, SkillLevel.HIGH]:
                print(f"  -> Invalid skill level detected: {user.skill_level}")
                
                # Map old values to new enum values
                if user.skill_level in ["Beginner", "beginner", "low"]:
                    user.skill_level = SkillLevel.LOW
                elif user.skill_level in ["Intermediate", "intermediate", "med", "medium"]:
                    user.skill_level = SkillLevel.MEDIUM
                elif user.skill_level in ["Advanced", "advanced", "Expert", "expert", "high"]:
                    user.skill_level = SkillLevel.HIGH
                else:
                    # Default to medium if we can't map it
                    user.skill_level = SkillLevel.MEDIUM
                
                print(f"  -> Fixed to: {user.skill_level}")
                fixed_count += 1
        
        if fixed_count > 0:
            db.commit()
            print(f"\nFixed {fixed_count} users with invalid skill levels")
        else:
            print("\nNo users needed fixing")
        
        return True
        
    except Exception as e:
        print(f"Error fixing skill levels: {e}")
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    fix_skill_levels()