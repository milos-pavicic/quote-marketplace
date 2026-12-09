from fastapi import APIRouter

from app.auth.dependencies import Installer
from app.db import DbSession
from app.models import Quote
from app.schemas import QuoteRead, QuoteUpdate, QuoteWithProject
from app.services import quotes
from app.services.projects import redact_project_for_installer

router = APIRouter(prefix="/api/quotes", tags=["quotes"])


def _attach_project(quote: Quote, installer_id: int) -> QuoteWithProject:
    # The project is set explicitly through redact_project_for_installer, never read from the
    # ORM object, which would let Pydantic pick ProjectDetail and leak the address.
    quote_read = QuoteRead.model_validate(quote)
    return QuoteWithProject(
        **quote_read.model_dump(), project=redact_project_for_installer(quote.project, installer_id)
    )


@router.get("")
def list_my_quotes(installer: Installer, db: DbSession) -> list[QuoteWithProject]:
    return [_attach_project(q, installer.id) for q in quotes.list_installer_quotes(db, installer)]


@router.patch("/{quote_id}")
def update_quote(
    quote_id: int, body: QuoteUpdate, installer: Installer, db: DbSession
) -> QuoteRead:
    return QuoteRead.model_validate(quotes.update_quote(db, installer, quote_id, body))


@router.post("/{quote_id}/withdraw")
def withdraw_quote(quote_id: int, installer: Installer, db: DbSession) -> QuoteRead:
    return QuoteRead.model_validate(quotes.withdraw_quote(db, installer, quote_id))
