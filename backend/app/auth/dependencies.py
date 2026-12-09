from collections.abc import Callable
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status

from app.auth.sessions import get_user_by_token
from app.db import DbSession
from app.models import Role, User


def get_current_user(db: DbSession, session_token: Annotated[str | None, Cookie()] = None) -> User:
    user = get_user_by_token(db, session_token) if session_token else None
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not logged in")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(role: Role) -> Callable[[User], User]:
    def check(user: CurrentUser) -> User:
        if user.role != role:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Not allowed for your role")
        return user

    return check


Homeowner = Annotated[User, Depends(require_role(Role.HOMEOWNER))]
Installer = Annotated[User, Depends(require_role(Role.INSTALLER))]
