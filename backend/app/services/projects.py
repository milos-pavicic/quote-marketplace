from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import Project, ProjectStatus, Quote, QuoteStatus, User
from app.schemas import ProjectCreate, ProjectDetail, ProjectPublic
from app.services.errors import NotFoundError


def create_project(db: Session, owner: User, data: ProjectCreate) -> Project:
    project = Project(owner=owner, **data.model_dump())
    db.add(project)
    db.commit()
    return project


def list_own_projects(db: Session, owner: User) -> list[Project]:
    query = select(Project).where(Project.owner_id == owner.id).order_by(Project.created_at.desc())
    return list(db.scalars(query))


def get_own_project(db: Session, owner: User, project_id: int) -> Project:
    # Scoped by owner: someone else's project is "not found", never "forbidden".
    project = db.scalar(
        select(Project).where(Project.id == project_id, Project.owner_id == owner.id)
    )
    if project is None:
        raise NotFoundError("Project not found")
    return project


def list_open_projects(db: Session, state: str | None) -> list[Project]:
    query = select(Project).where(Project.status == ProjectStatus.OPEN)
    if state:
        query = query.where(Project.state == state)
    return list(db.scalars(query.order_by(Project.created_at.desc())))


def get_visible_project(db: Session, installer: User, project_id: int) -> Project:
    """Open projects, plus closed ones this installer quoted on. Anything else is 404."""
    has_quoted = (
        select(Quote.id)
        .where(Quote.project_id == Project.id, Quote.installer_id == installer.id)
        .exists()
    )
    project = db.scalar(
        select(Project).where(
            Project.id == project_id, or_(Project.status == ProjectStatus.OPEN, has_quoted)
        )
    )
    if project is None:
        raise NotFoundError("Project not found")
    return project


def redact_project_for_installer(
    project: Project, installer_id: int
) -> ProjectDetail | ProjectPublic:
    """The only way an installer response gets a project: the street address goes
    only to the installer whose quote was accepted."""
    has_won = any(
        quote.installer_id == installer_id and quote.status == QuoteStatus.ACCEPTED
        for quote in project.quotes
    )
    if has_won:
        return ProjectDetail.model_validate(project)
    return ProjectPublic.model_validate(project)
