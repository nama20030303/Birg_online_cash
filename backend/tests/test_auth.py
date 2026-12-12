from tests.conftest import client, TestingSession
from app.models.user import User

def test_register_and_login():
    r = client.post("/api/v1/auth/register", json={"email": "test1@example.com", "password": "password123", "display_name": "Test"})
    assert r.status_code == 201, r.text
    r = client.post("/api/v1/auth/login", json={"email": "test1@example.com", "password": "password123"})
    assert r.status_code == 200, r.text
    data = r.json()
    assert "access_token" in data and "refresh_token" in data

def test_duplicate_register():
    client.post("/api/v1/auth/register", json={"email": "dup@example.com", "password": "password123"})
    r = client.post("/api/v1/auth/register", json={"email": "dup@example.com", "password": "password123"})
    assert r.status_code == 400

def test_wrong_password():
    client.post("/api/v1/auth/register", json={"email": "wrong@example.com", "password": "password123"})
    r = client.post("/api/v1/auth/login", json={"email": "wrong@example.com", "password": "wrongpass"})
    assert r.status_code == 401
