from fastapi import APIRouter, status

from app.auth.dependencies import Homeowner
from app.db import DbSession
from app.schemas import ProjectCreate, ProjectDetail, QuoteRead, QuoteSort, SortOrder
from app.services import projects, quotes

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_project(body: ProjectCreate, owner: Homeowner, db: DbSession) -> ProjectDetail:
    return ProjectDetail.model_validate(projects.create_project(db, owner, body))


@router.get("")
def list_projects(owner: Homeowner, db: DbSession) -> list[ProjectDetail]:
    return [ProjectDetail.model_validate(p) for p in projects.list_own_projects(db, owner)]


@router.get("/{project_id}")
def get_project(project_id: int, owner: Homeowner, db: DbSession) -> ProjectDetail:
    return ProjectDetail.model_validate(projects.get_own_project(db, owner, project_id))


@router.get("/{project_id}/quotes")
def list_project_quotes(
    project_id: int, sort: QuoteSort, owner: Homeowner, db: DbSession, order: SortOrder = "asc"
) -> list[QuoteRead]:
    project_quotes = quotes.list_project_quotes(db, owner, project_id, sort, order)
    return [QuoteRead.model_validate(quote) for quote in project_quotes]


@router.post("/{project_id}/quotes/{quote_id}/accept")
def accept_quote(project_id: int, quote_id: int, owner: Homeowner, db: DbSession) -> QuoteRead:
    return QuoteRead.model_validate(quotes.accept_quote(db, owner, project_id, quote_id))
