from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Project, ProjectStatus, Quote, QuoteStatus, User
from app.schemas import QuoteCreate, QuoteUpdate
from app.services.errors import BusinessRuleError, NotFoundError


def lock_project(db: Session, project_id: int) -> Project:
    """Every quote change starts here. SELECT ... FOR UPDATE makes other changes to the
    same project wait until this transaction commits, so they happen one at a time."""
    project = db.scalar(select(Project).where(Project.id == project_id).with_for_update())
    if project is None:
        raise NotFoundError("Project not found")
    return project


def create_quote(db: Session, installer: User, project_id: int, data: QuoteCreate) -> Quote:
    project = lock_project(db, project_id)
    if project.status != ProjectStatus.OPEN:
        raise BusinessRuleError("Project is closed")
    quote = Quote(project=project, installer=installer, **data.model_dump())
    db.add(quote)
    db.commit()
    return quote


def list_installer_quotes(db: Session, installer: User) -> list[Quote]:
    query = select(Quote).where(Quote.installer_id == installer.id)
    return list(db.scalars(query.order_by(Quote.created_at.desc())))


def update_quote(db: Session, installer: User, quote_id: int, data: QuoteUpdate) -> Quote:
    quote = _get_own_pending_quote(db, installer, quote_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(quote, field, value)
    db.commit()
    return quote


def withdraw_quote(db: Session, installer: User, quote_id: int) -> Quote:
    quote = _get_own_pending_quote(db, installer, quote_id)
    quote.status = QuoteStatus.WITHDRAWN
    db.commit()
    return quote


def _get_own_pending_quote(db: Session, installer: User, quote_id: int) -> Quote:
    """This installer's quote, with its project locked, and only while it's pending."""
    quote = db.scalar(select(Quote).where(Quote.id == quote_id, Quote.installer_id == installer.id))
    if quote is None:
        raise NotFoundError("Quote not found")
    lock_project(db, quote.project_id)
    # Read the status again now that we hold the lock: another request (an accept)
    # may have changed it while we were waiting.
    db.refresh(quote)
    if quote.status != QuoteStatus.PENDING:
        raise BusinessRuleError("Quote is no longer pending")
    return quote
