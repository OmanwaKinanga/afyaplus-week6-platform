"""JWT login and role checks. Reused by every protected route (triage and agent)."""
import hmac
import os
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET", "change-me-in-env-file")
ALGORITHM = "HS256"
TOKEN_MINUTES = 60

# Demo staff accounts for the capstone. A real system would use a database with hashed passwords.
USERS = {
    "nurse.wanjiru": {"password": os.getenv("DEMO_PASSWORD", "afya-demo-2024"), "role": "nurse"},
    "dr.otieno": {"password": os.getenv("DEMO_PASSWORD", "afya-demo-2024"), "role": "doctor"},
    "reception.amina": {"password": os.getenv("DEMO_PASSWORD", "afya-demo-2024"), "role": "receptionist"},
    "admin.kamau": {"password": os.getenv("DEMO_PASSWORD", "afya-demo-2024"), "role": "admin"},
}

bearer = HTTPBearer(auto_error=False)


def login(username: str, password: str) -> dict:
    user = USERS.get(username)
    if not user or not hmac.compare_digest(user["password"], password):
        raise HTTPException(status_code=401, detail="Wrong username or password")
    expires = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTES)
    token = jwt.encode({"sub": username, "role": user["role"], "exp": expires}, JWT_SECRET, algorithm=ALGORITHM)
    return {"access_token": token, "role": user["role"], "expires_in_minutes": TOKEN_MINUTES}


def current_user(creds: HTTPAuthorizationCredentials = Depends(bearer)) -> dict:
    if creds is None:
        raise HTTPException(status_code=401, detail="Missing token. Log in at /token first.",
                            headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(creds.credentials, JWT_SECRET, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Token is invalid or expired.",
                            headers={"WWW-Authenticate": "Bearer"})
    return {"username": payload["sub"], "role": payload["role"]}


def require_roles(*roles: str):
    def checker(user: dict = Depends(current_user)) -> dict:
        if user["role"] not in roles:
            raise HTTPException(status_code=403,
                                detail=f"Role '{user['role']}' is not allowed here. Allowed: {', '.join(roles)}")
        return user
    return checker
