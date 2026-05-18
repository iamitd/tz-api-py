from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.schemas import (
    DeleteMode,
    DepartmentCreate,
    DepartmentDetail,
    DepartmentRead,
    DepartmentUpdate,
    EmployeeCreate,
    EmployeeRead,
)
from app.services import (
    ConflictError,
    NotFoundError,
    create_department,
    create_employee,
    delete_department,
    get_department_detail,
    update_department,
)

router = APIRouter(prefix="/departments", tags=["departments"])
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


@router.post("/", response_model=DepartmentRead, status_code=status.HTTP_201_CREATED)
async def create_department_endpoint(
    data: DepartmentCreate,
    session: DbSession,
) -> DepartmentRead:
    try:
        return await create_department(session, data)
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except ConflictError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error


@router.get("/{department_id}", response_model=DepartmentDetail)
async def get_department_endpoint(
    department_id: int,
    depth: Annotated[int, Query(ge=0, le=5)] = 1,
    include_employees: bool = True,
    session: DbSession = None,
) -> DepartmentDetail:
    try:
        return await get_department_detail(session, department_id, depth, include_employees)
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@router.patch("/{department_id}", response_model=DepartmentRead)
async def update_department_endpoint(
    department_id: int,
    data: DepartmentUpdate,
    session: DbSession,
) -> DepartmentRead:
    try:
        return await update_department(session, department_id, data)
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except ConflictError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error


@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_department_endpoint(
    department_id: int,
    mode: DeleteMode,
    reassign_to_department_id: Annotated[int | None, Query()] = None,
    session: DbSession = None,
) -> None:
    try:
        await delete_department(session, department_id, mode, reassign_to_department_id)
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except ConflictError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error


@router.post(
    "/{department_id}/employees/",
    response_model=EmployeeRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_employee_endpoint(
    department_id: int,
    data: EmployeeCreate,
    session: DbSession,
) -> EmployeeRead:
    try:
        return await create_employee(session, department_id, data)
    except NotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
