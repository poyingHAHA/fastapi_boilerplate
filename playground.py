from fastapi import FastAPI, Header
from typing import Optional
from pydantic import BaseModel

app = FastAPI()

@app.get("/")
async def read_root():
    return {"Hello": "World"}

# path parameter example
@app.get("/greet/{name}")
async def greet_name(name: str):
    return {"message": f"Hello, {name}!"}

# query parameter example ?username=yourname
@app.get("/welcome/")
async def welcome_user(username: str):
    return {"message": f"Welcome, {username}!"}

# optional query parameter example ?age=25
@app.get("/profile/")
async def user_profile(age: Optional[int] = None):
    if age:
        return {"message": f"Your age is {age}."}
    return {"message": "Age not provided."}

# multiple query parameters example ?item=book&quantity=3
@app.get("/order")
async def order_item(item: str, quantity: int):
    return {"order": f"You have ordered {quantity} of {item}."}

## Request Body
# the User model, fastapi allow to define data model using pydantic
class UserSchema(BaseModel):
    username:str
    email:str

@app.post("/user")
async def create_user(user: UserSchema):
    return {"message": f"User {user.username} with email {user.email} created successfully."}

# Header parameter example
@app.get('/headers')
async def get_all_request_headers(
    user_agent: Optional[str] = Header(None),
    accept_encoding: Optional[str] = Header(None),
    referer: Optional[str] = Header(None),
    connection: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
    host: Optional[str] = Header(None),
):
    request_headers = {}
    request_headers["User-Agent"] = user_agent
    request_headers["Accept-Encoding"] = accept_encoding
    request_headers["Referer"] = referer
    request_headers["Accept-Language"] = accept_language
    request_headers["Connection"] = connection
    request_headers["Host"] = host

    return request_headers