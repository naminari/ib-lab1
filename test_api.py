import os, tempfile, sqlite3
from app import app
import json

def test_login_and_protected():
    client = app.test_client()
    # login
    rv = client.post("/auth/login", json={"username":"admin","password":"admin123"})
    assert rv.status_code == 200
    data = rv.get_json()
    assert "access_token" in data
    token = data["access_token"]
    # access protected
    rv2 = client.get("/api/data", headers={"Authorization":f"Bearer {token}"})
    assert rv2.status_code == 200
    d2 = rv2.get_json()
    assert "users" in d2
