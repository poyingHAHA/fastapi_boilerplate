import logging
import uuid
from datetime import datetime, timedelta
import jwt
from passlib.context import CryptContext
from itsdangerous import SignatureExpired, URLSafeTimedSerializer, BadSignature
from fastapi import HTTPException
from src.config import Config

# Passlib's CryptContext class allows us to specify which hashing algorithms to use. 
# In this case, we create a passwd_context object configured to use the Bcrypt algorithm
passwd_context = CryptContext(schemes=["bcrypt"])

ACCESS_TOKEN_EXPIRY = 3600

# we use the URLSafeTimedSerializer to create tokens that can be safely included in URLs, such as for email verification or password reset links.
# The serializer is initialized with a secret key and a salt. The secret key is used to sign the token, ensuring its integrity and authenticity, while the salt adds an additional layer of security by making it more resistant to certain types of attacks.
serializer = URLSafeTimedSerializer(
    secret_key=Config.JWT_SECRET, salt="email-configuration"
)

def generate_passwd_hash(password: str) -> str:
    hash = passwd_context.hash(password)

    return hash

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return passwd_context.verify(plain_password, hashed_password)

# Access tokens are going to be short lived and for security reasons 
# we shall create long-lived refresh tokens to allow us create new access tokens once they are expired.
def create_access_token(user_data: dict, expiry: timedelta=None, refresh: bool=False) -> str:
    payload = {
        'user': user_data,
        'exp': datetime.now() + (expiry if expiry else timedelta(seconds=ACCESS_TOKEN_EXPIRY)),
        'jti': str(uuid.uuid4()), # unique identifier for the token, it is necessary for token revocation
        'refresh': refresh
    }
    
    # the secret key is used to sign the token to ensure its integrity and authenticity
    # In case anyone tampers with the token, the signature will no longer be valid
    token = jwt.encode(payload, Config.JWT_SECRET, algorithm=Config.JWT_ALGORITHM)
    
    return token

def decode_token(token: str) -> dict:
    try:
        token_data = jwt.decode(
            jwt=token,
            key=Config.JWT_SECRET,
            algorithms=[Config.JWT_ALGORITHM]
        )
        
        return token_data
    
    except jwt.PyJWTError as jwte:
        logging.exception(f"Error decoding token: {jwte}")
        raise
    except Exception as e:
        logging.exception(f"Unexpected error decoding token: {e}")
        raise
    
def create_url_safe_token(data: dict):

    token = serializer.dumps(data)

    return token

def decode_url_safe_token(token:str):
    try:
        token_data = serializer.loads(token)

        return token_data
    
    except Exception as e:
        logging.error(str(e))