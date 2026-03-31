import aioredis
from src.config import Config

# expiration time for blocklist entries to 3600 seconds (1 hour)
JTI_EXPIRY = 3600

# token_blocklist = aioredis.StrictRedis(
#     host=Config.REDIS_HOST, port=Config.REDIS_PORT, db=0
# )
token_blocklist = aioredis.from_url(Config.REDIS_URL)

# 當使用這登出時需要將該access token 封鎖3600s，因為我們的access token過期時間也是3600s
async def add_jti_to_blocklist(jti: str) -> None:
    await token_blocklist.set(name=jti, value="", ex=JTI_EXPIRY)

# The token_in_blocklist function checks if a given JTI is in the blocklist by attempting to retrieve it from Redis; 
# it returns True if the JTI is found and False otherwise.
async def token_in_blocklist(jti:str) -> bool:
    jti =  await token_blocklist.get(jti)

    return jti is not None