from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import time
import os
import jwt
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta

# Configuration
JWT_SECRET = os.getenv('JWT_SECRET', 'supersecretkey')
JWT_ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRES_SECONDS = 3600
RATE_LIMIT_PER_MINUTE = int(os.getenv('RATE_LIMIT_PER_MINUTE', '100'))  # requests per minute
PAGE_SIZE_DEFAULT = int(os.getenv('PAGE_SIZE_DEFAULT', '25'))
CLIENT_ID = os.getenv('OAS_CLIENT_ID', 'my_client')
CLIENT_SECRET = os.getenv('OAS_CLIENT_SECRET', 'secret')

app = FastAPI(title="Mock SaaS API - Customers")

# In-memory stores
_tokens_issue_times: Dict[str, float] = {}
_rate_limits: Dict[str, Dict[str, Any]] = {}  # client_ip -> {window_start, count}

# Generate 500 customer records on startup
CUSTOMERS: List[Dict[str, Any]] = []
BASE_DATE = datetime(2025, 8, 1)
for i in range(1, 501):
    modified = BASE_DATE + timedelta(days=(i % 60))
    CUSTOMERS.append({
        "customer_id": i,
        "name": f"Customer {i}",
        "email": f"customer{i}@example.com",
        "modified_at": modified.strftime("%Y-%m-%dT%H:%M:%S"),
    })

# Pydantic models
class OAuthRequest(BaseModel):
    client_id: str
    client_secret: str

class CustomersResponse(BaseModel):
    data: List[Dict[str, Any]]
    next_cursor: Optional[int]

# Helpers
def create_access_token(client_id: str) -> str:
    now = datetime.utcnow()
    payload = {
        "sub": client_id,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=ACCESS_TOKEN_EXPIRES_SECONDS)).timestamp()),
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    _tokens_issue_times[token] = time.time()
    return token

async def get_client_ip(request: Request) -> str:
    # Basic client identification for rate limiting; prefer X-Forwarded-For if present
    xff = request.headers.get("x-forwarded-for")
    if xff:
        return xff.split(",")[0].strip()
    return request.client.host if request.client else "unknown"

async def check_rate_limit(client_id: str):
    now = int(time.time())
    window = now // 60  # minute window
    rl = _rate_limits.get(client_id)
    if rl is None or rl.get("window_start") != window:
        _rate_limits[client_id] = {"window_start": window, "count": 0}
        rl = _rate_limits[client_id]
    rl["count"] += 1
    if rl["count"] > RATE_LIMIT_PER_MINUTE:
        raise HTTPException(status_code=429, detail={"message": "Rate limit exceeded"})

def verify_token(token: str) -> Dict[str, Any]:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail={"message": "Token expired"})
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail={"message": "Invalid token"})

# Endpoints
@app.post("/oauth/token")
async def oauth_token(req: OAuthRequest):
    # For demo purposes accept one client id/secret pair
    if req.client_id != CLIENT_ID or req.client_secret != CLIENT_SECRET:
        raise HTTPException(status_code=401, detail={"message": "Invalid client credentials"})
    token = create_access_token(req.client_id)
    return {"access_token": token, "expires_in": ACCESS_TOKEN_EXPIRES_SECONDS}

@app.get("/customers", response_model=CustomersResponse)
async def get_customers(request: Request, cursor: Optional[int] = None, page_size: int = PAGE_SIZE_DEFAULT, modified_after: Optional[str] = None):
    # Rate limiting per client IP
    client_ip = await get_client_ip(request)
    await check_rate_limit(client_ip)

    # Authorization
    auth = request.headers.get("authorization")
    if not auth or not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail={"message": "Missing Bearer token"})
    token = auth.split(" ", 1)[1]
    verify_token(token)

    # Apply modified_after filter if provided
    filtered = CUSTOMERS
    if modified_after:
        try:
            ma = datetime.fromisoformat(modified_after)
        except Exception:
            raise HTTPException(status_code=400, detail={"message": "modified_after must be ISO datetime"})
        filtered = [c for c in CUSTOMERS if datetime.fromisoformat(c["modified_at"]) > ma]

    # Pagination: cursor is integer index into the filtered list
    start = cursor if cursor is not None else 0
    if start < 0:
        raise HTTPException(status_code=400, detail={"message": "cursor must be >= 0"})
    end = start + page_size
    page = filtered[start:end]
    next_cursor = end if end < len(filtered) else None

    return {"data": page, "next_cursor": next_cursor}

@app.get("/health")
async def health():
    return {"status": "ok", "now": datetime.utcnow().isoformat()}

