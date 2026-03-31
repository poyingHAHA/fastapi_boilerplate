import pytest
from fastapi.testclient import TestClient

class TestTagsRoutes:
    def test_get_all_tags(self, client: TestClient):
        response = client.get("/api/v1/tags/")
        assert response.status_code == 200

    def test_create_tag(self, client: TestClient):
        tag_data = {"name": "fiction"}
        response = client.post("/api/v1/tags/", json=tag_data)
        assert response.status_code in [200, 201]

    def test_add_tags_to_book(self, client: TestClient):
        tag_data = {"tags": [{"name": "fiction"}]}
        response = client.post("/api/v1/tags/book/book123/tags", json=tag_data)
        assert response.status_code == 200
