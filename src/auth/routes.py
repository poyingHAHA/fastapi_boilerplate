from fastapi import APIRouter, Depends, status
from .schemas import EmailModel, PasswordResetRequestModel, UserCreateModel, UserModel, UserLoginModel, UserBooksModel, PasswordResetConfirmModel
from .service import UserService
from src.db.main import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from .utils import create_access_token, verify_password, create_url_safe_token, decode_url_safe_token, generate_passwd_hash
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from fastapi import BackgroundTasks
from datetime import timedelta, datetime
from .dependencies import (
    AccessTokenBearer,
    RefreshTokenBearer,
    get_current_user,
    RoleChecker
)
from src.db.redis import add_jti_to_blocklist
from src.mail import MailService
from src.config import Config
from src.errors import UserNotFound
from src.celery_tasks import send_email as send_email_task

REFRESH_TOKEN_EXPIRY = 2

auth_router = APIRouter()
# 為什麼不用 Depends(get_current_user)？
# 因為這個 route 是用來註冊新使用者的，不需要驗證已登入使用者的身份
user_service = UserService()
role_checker = RoleChecker(['admin', 'user'])
mail_service = MailService()

@auth_router.post(
    "/signup", status_code=status.HTTP_201_CREATED
)
async def signup(
    user_data: UserCreateModel,
    bg_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
):
    """
    With these functions, we can manage user email verification during signup. Here’s the process flow:

    1. A user creates an account with a valid email address.
    2. An email verification link is sent to the user’s email with a unique token to prevent spam.
    3. The user clicks the verification link.
    4. The user is redirected to our app, and upon successful verification, we send them a success response.
    """
    email = user_data.email
    user_exists = await user_service.user_exists(email, session)
    if user_exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists.",
        )
    new_user = await user_service.create_user(user_data, session)
    
    token = create_url_safe_token({"email": email})
    redirect_link = f"http://{Config.DOMAIN}/api/v1/auth/verify/{token}"
    html_message = f"""
    <h1>Verify your Email</h1>
    <p>Please click this <a href="{redirect_link}">link</a> to verify your email</p>
    """
    # await mail_service.send_email(email, "Verify your email", html_message)
    bg_tasks.add_task(mail_service.send_email, email, "Verify your email", html_message)
    
    return {
        "message": "Account Created! Check email to verify your account",
        "user": new_user,
    }

@auth_router.get("/verify/{token}")
async def verify_user_account(token: str, session: AsyncSession = Depends(get_session)):

    token_data = decode_url_safe_token(token)

    user_email = token_data.get("email")

    if user_email:
        user = await user_service.get_user_by_email(user_email, session)

        if not user:
            raise UserNotFound()

        await user_service.update_user(user, {"is_verified": True}, session)

        return JSONResponse(
            content={"message": "Account verified successfully"},
            status_code=status.HTTP_200_OK,
        )

    return JSONResponse(
        content={"message": "Error occured during verification"},
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )

@auth_router.post("/login")
async def login(
    login_data: UserLoginModel,
    session: AsyncSession = Depends(get_session)
):
    email = login_data.email
    password = login_data.password
    
    user = await user_service.get_user_by_email(email, session)
    
    if user is not None:
        password_valid = verify_password(password, user.password_hash)
        
        if password_valid:
            access_token = create_access_token(
                user_data={"email": user.email, "user_uid": str(user.uid)}
            )

            refresh_token = create_access_token(
                user_data={"email": user.email, "user_uid": str(user.uid)},
                refresh=True,
                expiry=timedelta(days=REFRESH_TOKEN_EXPIRY),
            )
            
            return JSONResponse(
                content={
                    "message": "Login successful",
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                    "user"  : {
                        "email": user.email,
                        "uid": str(user.uid),
                    },
                }
            )
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid email or password.",
    )
    
@auth_router.get("/refresh_token")
async def get_new_access_token(token_details: dict = Depends(RefreshTokenBearer())):
    expiry_timestamp = token_details["exp"]

    # refresh token沒過期就給新的access token
    if datetime.fromtimestamp(expiry_timestamp) > datetime.now():
        new_access_token = create_access_token(user_data=token_details["user"])

        return JSONResponse(content={"access_token": new_access_token})

    # 如果refresh token過期
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Or expired token"
    )
    
@auth_router.post("/logout")
async def revoke_token(
    token_details: dict = Depends(AccessTokenBearer())
):
    jti = token_details["jti"]
    await add_jti_to_blocklist(jti)
    
    return JSONResponse(content={"message": "Token successfully revoked"}, status_code=status.HTTP_200_OK)

@auth_router.post("/password-reset-request")
async def password_reset_request(email_data: PasswordResetRequestModel):
    email = email_data.email
    token = create_url_safe_token({"email": email})
    reset_link = f"http://{Config.DOMAIN}auth/password-reset-confirm/{token}"
    html_message = f"""
    <h1>Password Reset Request</h1>
    <p>Please click this <a href="{reset_link}">link</a> to reset your password</p>
    """
    await mail_service.send_email(email, "Password Reset Request", html_message)
    
    return JSONResponse(content={"message": "Password reset link sent to email"}, status_code=status.HTTP_200_OK)

@auth_router.post("/password-reset-confirm/{token}")
async def password_reset_confirm(
    token: str, 
    password_data: PasswordResetConfirmModel, 
    session: AsyncSession = Depends(get_session)
):
    token_data = decode_url_safe_token(token)

    email = token_data.get("email")

    if email is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid token")

    try:
        user = await user_service.get_user_by_email(email, session)

        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        if password_data.new_password != password_data.confirm_password:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Passwords do not match")

        new_password_hash = generate_passwd_hash(password_data.new_password)

        await user_service.update_user(user, {"password_hash": new_password_hash}, session)
    except Exception as e:
        return JSONResponse(content={"message": f"Error resetting password: {str(e)}"}, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return JSONResponse(content={"message": "Password reset successful"}, status_code=status.HTTP_200_OK)

@auth_router.get("/me", response_model=UserBooksModel)
async def get_current_user(
    current_user = Depends(get_current_user),
    _: bool = Depends(role_checker)
):
    return current_user

@auth_router.post("/send_email")
async def send_email(email: EmailModel):
    html = "<h1>Welcome to the app</h1>"
    subject = "Welcome to our app"
    # message = mail_service.send_email(email.addresses, subject, html)
    send_email_task.delay(email.addresses, subject, html)
    return JSONResponse(content={"message": "Email sent successfully"}, status_code=status.HTTP_200_OK)