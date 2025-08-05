import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models import User
from app.auth import get_password_hash

def test_signup(client: TestClient, test_user_data):
    """Test user signup."""
    response = client.post("/auth/signup", json=test_user_data)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == test_user_data["email"]
    assert data["name"] == test_user_data["name"]
    assert "id" in data

def test_signup_duplicate_email(client: TestClient, test_user_data):
    """Test signup with duplicate email."""
    # First signup
    client.post("/auth/signup", json=test_user_data)
    
    # Second signup with same email
    response = client.post("/auth/signup", json=test_user_data)
    assert response.status_code == 400
    assert "Email already registered" in response.json()["detail"]

def test_login(client: TestClient, test_user_data):
    """Test user login."""
    # First create user
    client.post("/auth/signup", json=test_user_data)
    
    # Login
    login_data = {
        "username": test_user_data["email"],
        "password": test_user_data["password"]
    }
    response = client.post("/auth/login", data=login_data)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_json(client: TestClient, test_user_data):
    """Test user login with JSON payload."""
    # First create user
    client.post("/auth/signup", json=test_user_data)
    
    # Login with JSON
    login_data = {
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    }
    response = client.post("/auth/login-json", json=login_data)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_invalid_credentials(client: TestClient, test_user_data):
    """Test login with invalid credentials."""
    login_data = {
        "username": "nonexistent@example.com",
        "password": "wrongpassword"
    }
    response = client.post("/auth/login", data=login_data)
    assert response.status_code == 401

def test_get_current_user(client: TestClient, test_user_data):
    """Test getting current user info."""
    # Create and login user
    client.post("/auth/signup", json=test_user_data)
    login_response = client.post("/auth/login-json", json={
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    })
    token = login_response.json()["access_token"]
    
    # Get current user
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == test_user_data["email"]

def test_get_current_user_unauthorized(client: TestClient):
    """Test getting current user without token."""
    response = client.get("/auth/me")
    assert response.status_code == 401
