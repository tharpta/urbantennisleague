#!/usr/bin/env python3
"""
Script to create an admin user for the Urban Tennis League platform.
Run this from the backend directory: python create_admin.py
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models import User, Base, SkillLevel
from app.auth import get_password_hash

def create_admin_user():
    """Create an admin user."""
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    db: Session = SessionLocal()
    
    try:
        # Check if admin already exists
        admin_email = "admin@urbantennisleague.com"
        existing_admin = db.query(User).filter(User.email == admin_email).first()
        
        if existing_admin:
            print(f"Admin user already exists: {admin_email}")
            if not existing_admin.is_admin:
                existing_admin.is_admin = True
                db.commit()
                print("Updated existing user to admin status.")
            return existing_admin
        
        # Create new admin user
        admin_password = "admin123"  # Change this to a secure password
        hashed_password = get_password_hash(admin_password)
        
        admin_user = User(
            name="Admin User",
            email=admin_email,
            password_hash=hashed_password,
            city="San Francisco",
            skill_level=SkillLevel.HIGH,  # Use the enum directly
            ntrp_rating=4.5,
            is_admin=True
        )
        
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print(f"Admin user created successfully!")
        print(f"Email: {admin_email}")
        print(f"Password: {admin_password}")
        print(f"User ID: {admin_user.id}")
        print("\nIMPORTANT: Change the password after first login!")
        
        return admin_user
        
    except Exception as e:
        print(f"Error creating admin user: {e}")
        db.rollback()
        return None
    finally:
        db.close()

if __name__ == "__main__":
    create_admin_user()