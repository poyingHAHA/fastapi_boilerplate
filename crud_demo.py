from fastapi import FastAPI, status
from fastapi.exceptions import HTTPException
from pydantic import BaseModel
from typing import List, Optional
# books data
from src.books.books_data import books

app = FastAPI()

# Pydantic model for Book
class Book(BaseModel):
    id: int
    title: str
    author: str
    publisher: str
    published_date: str
    page_count: int
    language: str

class BookUpdateModel(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    publisher: Optional[str] = None
    page_count: Optional[int] = None
    language: Optional[str] = None

# fastapi simplifies the process of returning JSON responses, automatically converting Pydantic models and Python data structures into JSON.
@app.get("/books", response_model=List[Book])
async def get_all_books():
    return books

@app.post("/book", status_code=status.HTTP_201_CREATED)
async def create_a_book(book: Book)->dict:
    new_book = book.model_dump() # convert pydantic model to dict
    books.append(new_book)
    return new_book

@app.get("/book/{book_id}")
async def get_book(book_id: int) -> dict:
    for book in books:
        if book["id"] == book_id:
            return book
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

@app.patch("/book/{book_id}")
async def update_book(book_id: int, book_update: BookUpdateModel) -> dict:
    for book in books:
        if book["id"] == book_id:
            book_data = book_update.model_dump()
            for key, value in book_data.items():
                if value is not None:
                    book[key] = value
            return book
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

@app.delete("/book/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int) -> None:
    for index, book in enumerate(books):
        if book["id"] == book_id:
            del books[index]
            return {}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")