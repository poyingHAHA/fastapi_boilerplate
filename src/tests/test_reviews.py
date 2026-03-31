import pytest
from fastapi.testclient import TestClient

class TestReviewsRoutes:
    def test_get_all_reviews(self, client: TestClient):
        response = client.get("/api/v1/reviews/")
        assert response.status_code == 200

    def test_add_review(self, client: TestClient):
        review_data = {
            "rating": 5,
            "review_text": "Great book!"
        }
        response = client.post("/api/v1/reviews/book/book123", json=review_data)
        assert response.status_code in [200, 201]

    def test_delete_review(self, client: TestClient):
        response = client.delete("/api/v1/reviews/review123")
        assert response.status_code in [200, 204]
