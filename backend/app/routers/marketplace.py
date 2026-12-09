from fastapi import APIRouter, Depends, status

from app.auth.dependencies import Installer, require_role
from app.db import DbSession
from app.models import Role
from app.schemas import ProjectDetail, ProjectPublic, QuoteCreate, QuoteRead, UsState
from app.services import projects, quotes

router = APIRouter(prefix="/api/marketplace/projects", tags=["marketplace"])


@router.get("", dependencies=[Depends(require_role(Role.INSTALLER))])
def list_open_projects(db: DbSession, state: UsState | None = None) -> list[ProjectPublic]:
    return [ProjectPublic.model_validate(p) for p in projects.list_open_projects(db, state)]


@router.get("/{project_id}")
def get_project(
    project_id: int, installer: Installer, db: DbSession
) -> ProjectDetail | ProjectPublic:
    project = projects.get_visible_project(db, installer, project_id)
    return projects.redact_project_for_installer(project, installer.id)


@router.post("/{project_id}/quotes", status_code=status.HTTP_201_CREATED)
def create_quote(
    project_id: int, body: QuoteCreate, installer: Installer, db: DbSession
) -> QuoteRead:
    return QuoteRead.model_validate(quotes.create_quote(db, installer, project_id, body))
