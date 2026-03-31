import pytest
from fastapi.testclient import TestClient
from src.books.schemas import BookCreateModel

class TestBooksRoutes:
    def test_get_all_books(self, client: TestClient):
        response = client.get("/api/v1/books/")
        assert response.status_code == 200

    def test_create_book(self, client: TestClient):
        book_data = BookCreateModel(
            title="New Book",
            author="John Doe",
            publisher="Test Pub",
            published_date="2023-01-01",
            page_count=300,
            language="en"
        )
        response = client.post("/api/v1/books/", json=book_data.model_dump())
        assert response.status_code in [200, 201]
