from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Project, User
from app.schemas import ProjectCreate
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
