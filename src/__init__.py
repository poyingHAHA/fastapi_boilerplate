from fastapi import FastAPI
from src.books.routes import book_router
from src.auth.routes import auth_router
from src.reviews.routes import review_router
from src.tags.routes import tags_router
from contextlib import asynccontextmanager
from src.db.main import init_db
from src.errors import register_error_handlers
from src.middleware import register_middleware


version = 'v1'

# The code before the yield statement will execute first (when the server starts), 
# followed by the code after the yield statement, which will execute last (when the server stops).
@asynccontextmanager
async def lifespan(app: FastAPI):    
    print("Server is starting...")
    await init_db()  # initialize the database connection
    yield
    print("server is stopping")

app = FastAPI(
    title="Bookly",
    description="A REST API for a book review web service",
    version=version,
    # 因為我們用alembic來管理資料庫，所以不需要在這裡創建資料表了，否則每次啟動服務的時候都會嘗試創建資料表，這樣就失去了alembic的意義了
    # lifespan=lifespan # add the lifespan event to our application
)

register_error_handlers(app)
register_middleware(app)

# tags 是用來在 OpenAPI 文件中對路由進行分類的，這樣在 API 文檔中就可以更清晰地看到不同類型的路由。
app.include_router(book_router,prefix=f"/api/{version}/books", tags=['books'])
app.include_router(auth_router, prefix=f"/api/{version}/auth", tags=["auth"])
app.include_router(review_router, prefix=f"/api/{version}/reviews", tags=["reviews"])
app.include_router(tags_router, prefix=f"/api/{version}/tags", tags=["tags"])