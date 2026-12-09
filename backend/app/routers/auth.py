from typing import Annotated

from fastapi import APIRouter, Cookie, HTTPException, Response, status

from app.auth.dependencies import CurrentUser
from app.auth.sessions import SESSION_LIFETIME
from app.config import settings
from app.db import DbSession
from app.schemas import LoginRequest, RegisterRequest, UserRead
from app.services import users

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        "session_token",
        token,
        max_age=int(SESSION_LIFETIME.total_seconds()),
        httponly=True,  # JavaScript can't read it, so an XSS bug can't steal it
        samesite="lax",  # not sent on cross-site POSTs, which blocks CSRF
        secure=settings.cookie_secure,
    )


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest, db: DbSession, response: Response) -> UserRead:
    user, token = users.register(db, body.email, body.password, body.name, body.role)
    _set_session_cookie(response, token)
    return UserRead.model_validate(user)


@router.post("/login")
def login(body: LoginRequest, db: DbSession, response: Response) -> UserRead:
    result = users.login(db, body.email, body.password)
    if result is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    user, token = result
    _set_session_cookie(response, token)
    return UserRead.model_validate(user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    db: DbSession, response: Response, session_token: Annotated[str | None, Cookie()] = None
) -> None:
    # No cookie (e.g. a cross-site POST) changes nothing, so other sites can't log you out.
    if session_token:
        users.logout(db, session_token)
        response.delete_cookie("session_token")


@router.get("/me")
def get_me(user: CurrentUser) -> UserRead:
    return UserRead.model_validate(user)
