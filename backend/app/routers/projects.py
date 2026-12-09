from fastapi import APIRouter, status

from app.auth.dependencies import Homeowner
from app.db import DbSession
from app.schemas import ProjectCreate, ProjectDetail
from app.services import projects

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
