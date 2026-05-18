from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Department, Employee
from app.schemas import (
    DeleteMode,
    DepartmentCreate,
    DepartmentDetail,
    DepartmentRead,
    DepartmentTree,
    DepartmentUpdate,
)
from app.services.errors import ConflictError, NotFoundError


async def get_department_by_id(session: AsyncSession, department_id: int) -> Department | None:
    return await session.get(Department, department_id)


async def require_department(session: AsyncSession, department_id: int) -> Department:
    department = await get_department_by_id(session, department_id)
    if department is None:
        raise NotFoundError("Department not found")
    return department


async def create_department(session: AsyncSession, data: DepartmentCreate) -> Department:
    if data.parent_id is not None:
        await require_department(session, data.parent_id)

    department = Department(name=data.name, parent_id=data.parent_id)
    session.add(department)

    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise ConflictError("Department name must be unique within the same parent") from error

    await session.refresh(department)
    return department


async def is_descendant(
    session: AsyncSession,
    possible_child_id: int,
    possible_parent_id: int,
) -> bool:
    current = await get_department_by_id(session, possible_child_id)

    while current is not None and current.parent_id is not None:
        if current.parent_id == possible_parent_id:
            return True
        current = await get_department_by_id(session, current.parent_id)

    return False


async def update_department(
    session: AsyncSession,
    department_id: int,
    data: DepartmentUpdate,
) -> Department:
    department = await require_department(session, department_id)

    if data.name is not None:
        department.name = data.name

    if "parent_id" in data.model_fields_set:
        if data.parent_id == department_id:
            raise ConflictError("Department cannot be its own parent")

        if data.parent_id is not None:
            await require_department(session, data.parent_id)
            if await is_descendant(session, data.parent_id, department_id):
                raise ConflictError("Department cannot be moved into its own subtree")

        department.parent_id = data.parent_id

    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise ConflictError("Department name must be unique within the same parent") from error

    await session.refresh(department)
    return department


async def delete_department(
    session: AsyncSession,
    department_id: int,
    mode: DeleteMode,
    reassign_to_department_id: int | None = None,
) -> None:
    department = await require_department(session, department_id)

    if mode == DeleteMode.reassign:
        if reassign_to_department_id is None:
            raise ConflictError("reassign_to_department_id is required for reassign mode")
        if reassign_to_department_id == department_id:
            raise ConflictError("Department cannot reassign employees to itself")

        await require_department(session, reassign_to_department_id)

        await session.execute(
            update(Employee)
            .where(Employee.department_id == department_id)
            .values(department_id=reassign_to_department_id)
        )

    await session.delete(department)
    await session.commit()


async def list_departments(session: AsyncSession) -> list[Department]:
    result = await session.execute(
        select(Department).order_by(Department.created_at, Department.id)
    )
    return list(result.scalars().all())


async def list_child_departments(session: AsyncSession, parent_id: int) -> list[Department]:
    result = await session.execute(
        select(Department)
        .where(Department.parent_id == parent_id)
        .order_by(Department.created_at, Department.id)
    )
    return list(result.scalars().all())


async def build_department_tree(
    session: AsyncSession,
    department: Department,
    depth: int,
    include_employees: bool,
) -> DepartmentTree:
    from app.services.employees import list_department_employees

    employees = []
    if include_employees:
        employees = await list_department_employees(session, department.id)

    children = []
    if depth > 0:
        child_departments = await list_child_departments(session, department.id)
        children = [
            await build_department_tree(session, child, depth - 1, include_employees)
            for child in child_departments
        ]

    return DepartmentTree(
        **DepartmentRead.model_validate(department).model_dump(),
        employees=employees,
        children=children,
    )


async def get_department_detail(
    session: AsyncSession,
    department_id: int,
    depth: int,
    include_employees: bool,
) -> DepartmentDetail:
    from app.services.employees import list_department_employees

    department = await require_department(session, department_id)
    employees = []
    if include_employees:
        employees = await list_department_employees(session, department.id)

    child_departments = await list_child_departments(session, department.id) if depth > 0 else []
    children = [
        await build_department_tree(session, child, depth - 1, include_employees)
        for child in child_departments
    ]

    return DepartmentDetail(
        department=department,
        employees=employees,
        children=children,
    )
