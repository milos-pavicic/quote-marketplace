"""Session storage. Only these three functions know sessions live in Postgres."""

import hashlib
import secrets
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models import User, UserSession

SESSION_LIFETIME = timedelta(days=7)


def _hash(token: str) -> str:
    # Only the hash is stored, so a leaked database can't be used to log in.
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(db: Session, user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(UTC) + SESSION_LIFETIME
    db.add(UserSession(token_hash=_hash(token), user_id=user_id, expires_at=expires_at))
    return token


def get_user_by_token(db: Session, token: str) -> User | None:
    return db.scalar(
        select(User)
        .join(UserSession, UserSession.user_id == User.id)
        .where(UserSession.token_hash == _hash(token), UserSession.expires_at > func.now())
    )


def delete_session(db: Session, token: str) -> None:
    db.execute(delete(UserSession).where(UserSession.token_hash == _hash(token)))
