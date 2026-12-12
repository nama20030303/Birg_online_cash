from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.config import get_settings
from app.security.sandbox import sandbox_enabled
from app.api.v1 import auth, users, tasks, postbacks, finance, referrals, notifications, support, admin, content, manual_sbp

settings = get_settings()
limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.rate_limit_per_minute}/minute"])

app = FastAPI(title="PlayEarn API", version="1.0.0", description="Платформа заработка PlayEarn")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_url], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

# Fail closed on all money-changing and unverified partner routes. Never remove this
# guard before implementing atomic ledger/accounting and integration tests on PostgreSQL.
@app.middleware("http")
async def financial_safety_guard(request: Request, call_next):
    path = request.url.path
    if (((path.startswith("/api/v1/manual-sbp") and not sandbox_enabled(settings)) and path != "/api/v1/manual-sbp/status")
        or (path == "/api/v1/finance/withdrawals" and request.method == "POST")
        or (path.startswith("/api/v1/admin/") and request.method not in ("GET", "HEAD"))
        or path in ("/api/v1/tasks/sync", "/api/v1/tasks/offerwall-url")
        or (path.startswith("/api/v1/tasks/") and path.endswith("/start"))):
        return JSONResponse(status_code=503, content={"detail": "Функция отключена: интеграция и финансовый учёт не завершены"})
    return await call_next(request)

app.include_router(manual_sbp.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(tasks.router, prefix="/api/v1")
app.include_router(postbacks.router, prefix="/api/v1")
app.include_router(finance.router, prefix="/api/v1")
app.include_router(referrals.router, prefix="/api/v1")
app.include_router(notifications.router, prefix="/api/v1")
app.include_router(support.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.include_router(content.router, prefix="/api/v1")

@app.get("/health")
def health():
    return {"status": "ok", "service": "playearn-api"}

@app.get("/")
def root():
    return {"service": "PlayEarn", "docs": "/docs"}
