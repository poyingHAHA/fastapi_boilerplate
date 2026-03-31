import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient
import sys
sys.path.insert(0, '/home/poying/fastapi-bookly/src')

from src import app
from src.tests.mocks import (
    mock_user_service,
    mock_book_service,
    mock_review_service,
    mock_tag_service
)

@pytest.fixture
def client():
    with patch('src.books.routes.book_service', mock_book_service):
        with patch('src.auth.routes.user_service', mock_user_service):
            with patch('src.reviews.routes.review_service', mock_review_service):
                with patch('src.tags.routes.tag_service', mock_tag_service):
                    test_client = TestClient(app)
                    yield test_client

@pytest.fixture(autouse=True)
def mocks(monkeypatch):
    monkeypatch.setattr('src.mail.MailService.send_email', AsyncMock())
# Removed celery mock - not needed for tests
    monkeypatch.setattr('src.db.redis.add_jti_to_blocklist', AsyncMock())
    monkeypatch.setattr('src.auth.utils.verify_password', lambda p, h: True)
    monkeypatch.setattr('src.auth.utils.decode_token', lambda token: {'user': {'user_uid': '123'}})
    monkeypatch.setattr('src.auth.utils.create_access_token', lambda **kwargs: "eyJhbGciOiJIUzI1NiJ9.eyJ1c2VyIjp7InVpZCI6IjEyMyJ9fQ.fakevalidtoken")
