from fastapi import FastAPI, status
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import time
import logging

logger = logging.getLogger("uvicorn.access")
logger.disabled = True


def register_middleware(app: FastAPI):

    @app.middleware("http")
    async def custom_logging(request: Request, call_next):
        start_time = time.time()

        response = await call_next(request)
        processing_time = time.time() - start_time

        message = f"{request.client.host}:{request.client.port} - {request.method} - {request.url.path} - {response.status_code} completed after {processing_time}s"

        print(message)
        return response
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
        allow_credentials=True,
    )
    
    # TrustedHostMiddleware 是用來防止 HTTP Host header attacks 的，這種攻擊是通過修改 HTTP 請求中的 Host header 來欺騙服務器，使其認為請求來自於一個合法的域名，從而繞過安全檢查或者獲取敏感信息。
    # 舉例來說，如果你的服務器只允許來自於 example.com 的請求，但是攻擊者修改了 Host header 為 example.com，服務器就會認為這是一個合法的請求，從而繞過安全檢查或者獲取敏感信息。
    # 因此，使用 TrustedHostMiddleware 可以幫助你防止這種攻擊，確保你的服務器只接受來自於合法域名的請求。
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["*"],
    )