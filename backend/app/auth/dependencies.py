from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status

from app.auth.sessions import get_user_by_token
from app.db import DbSession
from app.models import User


def current_user(db: DbSession, session_token: Annotated[str | None, Cookie()] = None) -> User:
    user = get_user_by_token(db, session_token) if session_token else None
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not logged in")
    return user


CurrentUser = Annotated[User, Depends(current_user)]
