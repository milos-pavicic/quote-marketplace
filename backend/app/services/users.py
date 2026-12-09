from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.passwords import hash_password, verify_password
from app.auth.sessions import create_session, delete_session
from app.models import Role, User
from app.services.errors import BusinessRuleError


def _normalize_email(email: str) -> str:
    """Emails match without case or surrounding spaces."""
    return email.strip().lower()


# Compared against when the email is unknown, so both failures take the same time.
_DUMMY_HASH = hash_password("not-a-real-password")


def register(db: Session, email: str, password: str, name: str, role: Role) -> tuple[User, str]:
    """Creates the user and logs them in. Returns the user and their session token."""
    user = User(
        email=_normalize_email(email), password_hash=hash_password(password), name=name, role=role
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError as error:
        # The unique index decides, so two simultaneous sign-ups can't both succeed.
        if error.orig.diag.constraint_name != "users_email_key":  # type: ignore[union-attr]
            raise
        raise BusinessRuleError("Email already registered") from error
    token = create_session(db, user.id)
    db.commit()
    return user, token


def login(db: Session, email: str, password: str) -> tuple[User, str] | None:
    """Returns the user and a new session token, or None if the email or password is wrong."""
    user = db.scalar(select(User).where(User.email == _normalize_email(email)))
    if user is None:
        verify_password(_DUMMY_HASH, password)
        return None
    if not verify_password(user.password_hash, password):
        return None
    token = create_session(db, user.id)
    db.commit()
    return user, token


def logout(db: Session, token: str) -> None:
    delete_session(db, token)
    db.commit()
