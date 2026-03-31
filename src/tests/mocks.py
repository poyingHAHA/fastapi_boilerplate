from typing import List, Dict, Any
from pydantic import BaseModel
from unittest.mock import AsyncMock

# Real schemas
class UserCreateModel(BaseModel):
    first_name: str
    last_name: str
    username: str
    email: str
    password: str

class UserLoginModel(BaseModel):
    email: str
    password: str

class BookCreateModel(BaseModel):
    title: str
    author: str
    publisher: str
    published_date: str
    page_count: int
    language: str

class ReviewCreateModel(BaseModel):
    rating: int
    review_text: str

class TagCreateModel(BaseModel):
    name: str

class TagAddModel(BaseModel):
    tags: List[TagCreateModel]

# Mock data
mock_user = {"uid": "123", "email": "test@example.com"}
mock_book = {"uid": "1", "title": "Test Book"}
mock_review = {"uid": "r1", "rating": 5, "review_text": "Great!"}
mock_tag = {"uid": "t1", "name": "fiction"}

class MockUserService:
    async def create_user(self, data, session):
        return mock_user.copy()
    async def user_exists(self, email, session):
        return False
    async def get_user_by_email(self, email, session):
        return mock_user.copy()

class MockBookService:
    async def get_all_books(self, session):
        return [mock_book.copy()]
    async def create_book(self, data, user_uid, session):
        return mock_book.copy()

class MockReviewService:
    async def get_all_reviews(self, session):
        return [mock_review.copy()]
    async def add_review_to_book(self, *args, **kwargs):
        return mock_review.copy()

class MockTagService:
    async def get_tags(self, session):
        return [mock_tag.copy()]
    async def add_tag(self, tag_data, session):
        return mock_tag.copy()

mock_user_service = MockUserService()
mock_book_service = MockBookService()
mock_review_service = MockReviewService()
mock_tag_service = MockTagService()
