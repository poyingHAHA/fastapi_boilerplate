from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.db.main import get_session
from sqlalchemy.ext.asyncio import AsyncSession
from .utils import decode_token
from fastapi import Request, Depends, HTTPException, status
from src.db.redis import token_in_blocklist
from src.db.models import User
from src.errors import (
    AccountNotVerified,
    InvalidToken,
    RefreshTokenRequired,
    AccessTokenRequired,
    InsufficientPermission
)

from .service import UserService

user_service = UserService()

class TokenBearer(HTTPBearer):
    def __init__(self, auto_error=True):
        super().__init__(auto_error=auto_error)
        
    async def __call__(self, request: Request) -> HTTPAuthorizationCredentials | None:
        creds: HTTPAuthorizationCredentials | None = await super().__call__(request)

        if not creds or not creds.credentials:
            raise InvalidToken()

        token = creds.credentials.strip().removeprefix("Bearer ").strip()
        
        token_data = decode_token(token)

        if await token_in_blocklist(token_data["jti"]):
            raise InvalidToken()

        self.verify_token_data(token_data)

        return token_data
    
    def token_valid(self, token: str) -> bool:

        token_data = decode_token(token)

        return token_data is not None 
    
    def verify_token_data(self, token_data):
        raise NotImplementedError("Please Override this method in child classes")
    
# The AccessTokenBearer subclass overrides the verify_token_data method to ensure that the provided token is an access token.
class AccessTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        # 如果refresh是true的話表示原本的token已經過期
        if token_data and token_data["refresh"]:
            raise AccessTokenRequired()

class RefreshTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and not token_data["refresh"]:
            raise RefreshTokenRequired()

async def get_current_user(
    token_details: dict = Depends(AccessTokenBearer()),
    session: AsyncSession = Depends(get_session)
):
    user_email = token_details["user"]["email"]
    
    user = await user_service.get_user_by_email(user_email, session)
    
    return user

class RoleChecker:
    def __init__(self, allowed_roles: list[str]):
        self.allowed_roles = allowed_roles

    async def __call__(self, current_user: User = Depends(get_current_user)):
        if not current_user.is_verified:
            raise AccountNotVerified()
        if current_user.role not in self.allowed_roles:
            raise InsufficientPermission()
        
        return True