from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Employee
from app.schemas import EmployeeCreate
from app.services.departments import require_department


async def create_employee(
    session: AsyncSession,
    department_id: int,
    data: EmployeeCreate,
) -> Employee:
    await require_department(session, department_id)

    employee = Employee(
        department_id=department_id,
        full_name=data.full_name,
        position=data.position,
        hired_at=data.hired_at,
    )
    session.add(employee)
    await session.commit()
    await session.refresh(employee)
    return employee


async def list_department_employees(session: AsyncSession, department_id: int) -> list[Employee]:
    result = await session.execute(
        select(Employee)
        .where(Employee.department_id == department_id)
        .order_by(Employee.created_at, Employee.id)
    )
    return list(result.scalars().all())
