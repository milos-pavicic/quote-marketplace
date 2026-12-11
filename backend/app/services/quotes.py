from collections.abc import Callable
from decimal import Decimal

from sqlalchemy import Select, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Project, ProjectStatus, Quote, QuoteStatus, User
from app.schemas import QuoteCreate, QuoteSort, QuoteUpdate, SortOrder
from app.services.errors import BusinessRuleError, NotFoundError, get_violated_constraint
from app.services.pricing import calculate_price_per_watt
from app.services.projects import get_own_project


def _lock_project(db: Session, query: Select[Project], not_found: str) -> Project:
    """Every quote change starts here, before reading anything it checks. SELECT ... FOR UPDATE
    makes other changes to the same project wait until this transaction commits."""
    project = db.scalar(query.with_for_update())
    if project is None:
        raise NotFoundError(not_found)
    return project


def _lock_own_pending_quote(db: Session, installer: User, quote_id: int) -> Quote:
    """This installer's quote, with its project locked, and only while it's pending."""
    query = select(Project).join(Project.quotes)
    query = query.where(Quote.id == quote_id, Quote.installer_id == installer.id)
    project = _lock_project(db, query, "Quote not found")
    quote = next(quote for quote in project.quotes if quote.id == quote_id)
    if quote.status != QuoteStatus.PENDING:
        raise BusinessRuleError("Quote is no longer pending")
    return quote


def create_quote(db: Session, installer: User, project_id: int, data: QuoteCreate) -> Quote:
    query = select(Project).where(Project.id == project_id)
    project = _lock_project(db, query, "Project not found")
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
    quote = _lock_own_pending_quote(db, installer, quote_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(quote, field, value)
    db.commit()
    return quote


def withdraw_quote(db: Session, installer: User, quote_id: int) -> Quote:
    quote = _lock_own_pending_quote(db, installer, quote_id)
    quote.status = QuoteStatus.WITHDRAWN
    db.commit()
    return quote


# The winner first; withdrawn quotes never reach the list.
_STATUS_RANK = {QuoteStatus.ACCEPTED: 0, QuoteStatus.PENDING: 1, QuoteStatus.DECLINED: 2}

_SORT_KEYS: dict[str, Callable[[Quote], Decimal | int | str]] = {
    "installer": lambda quote: quote.installer_name.lower(),
    "systemSize": lambda quote: quote.system_size_kw,
    "totalPrice": lambda quote: quote.total_price,
    "pricePerWatt": lambda quote: calculate_price_per_watt(quote.total_price, quote.system_size_kw),
    "warranty": lambda quote: quote.warranty_years,
    "status": lambda quote: _STATUS_RANK[quote.status],
}


def list_project_quotes(
    db: Session, owner: User, project_id: int, sort: QuoteSort, order: SortOrder
) -> list[Quote]:
    """The owner's project's quotes for comparing, withdrawn ones left out."""
    project = get_own_project(db, owner, project_id)
    project_quotes = [q for q in project.quotes if q.status != QuoteStatus.WITHDRAWN]
    project_quotes.sort(key=lambda quote: quote.created_at)
    # Python's sort is stable, also with reverse=True: ties keep the oldest-first order.
    project_quotes.sort(key=_SORT_KEYS[sort], reverse=(order == "desc"))
    return project_quotes


def accept_quote(db: Session, owner: User, project_id: int, quote_id: int) -> Quote:
    """Accept one quote: it wins, every other pending quote is declined, the project closes."""
    query = select(Project).where(Project.id == project_id, Project.owner_id == owner.id)
    project = _lock_project(db, query, "Project not found")
    if project.status != ProjectStatus.OPEN:
        raise BusinessRuleError("Project is closed")
    quote = next((quote for quote in project.quotes if quote.id == quote_id), None)
    if quote is None:
        raise NotFoundError("Quote not found")
    if quote.status != QuoteStatus.PENDING:
        raise BusinessRuleError("Quote is no longer pending")

    for other in project.quotes:
        if other.status == QuoteStatus.PENDING and other is not quote:
            other.status = QuoteStatus.DECLINED
    quote.status = QuoteStatus.ACCEPTED
    project.status = ProjectStatus.CLOSED
    try:
        db.commit()
    except IntegrityError as error:
        # The backstop: the lock makes this unreachable, but if code ever skips the lock,
        # the database still refuses a second winner.
        if get_violated_constraint(error) != "one_winner_per_project":
            raise
        raise BusinessRuleError("Project already has an accepted quote") from error
    return quote
