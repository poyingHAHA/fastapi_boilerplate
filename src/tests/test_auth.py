import pytest
from fastapi.testclient import TestClient
from src.tests.mocks import UserCreateModel, UserLoginModel

class TestAuthRoutes:
    def test_signup_success(self, client: TestClient):
        user_data = UserCreateModel(
            first_name="John",
            last_name="Doe",
            username="johndoe",
            email="test@example.com",
            password="testpass123"
        )
        response = client.post("/api/v1/auth/signup", json=user_data.model_dump())
        assert response.status_code in [200, 201]

    def test_signup_user_exists(self, client: TestClient, monkeypatch):
        def mock_user_exists(email, session):
            return True
        monkeypatch.setattr('src.auth.routes.user_service.user_exists', mock_user_exists)

        user_data = UserCreateModel(
            first_name="John",
            last_name="Doe",
            username="johndoe2",
            email="exists@example.com",
            password="testpass123"
        )
        response = client.post("/api/v1/auth/signup", json=user_data.model_dump())
        assert response.status_code in [400, 422]

    def test_login_success(self, client: TestClient):
        login_data = UserLoginModel(email="user@example.com", password="correctpass")
        response = client.post("/api/v1/auth/login", json=login_data.model_dump())
        assert response.status_code == 200
