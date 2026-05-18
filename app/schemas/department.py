from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import NonEmptyStr200
from app.schemas.employee import EmployeeRead


class DepartmentCreate(BaseModel):
    name: NonEmptyStr200
    parent_id: int | None = None


class DepartmentUpdate(BaseModel):
    name: NonEmptyStr200 | None = None
    parent_id: int | None = None


class DepartmentRead(BaseModel):
    id: int
    name: str
    parent_id: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DepartmentTree(DepartmentRead):
    employees: list[EmployeeRead] = Field(default_factory=list)
    children: list[DepartmentTree] = Field(default_factory=list)


class DepartmentDetail(BaseModel):
    department: DepartmentRead
    employees: list[EmployeeRead] = Field(default_factory=list)
    children: list[DepartmentTree] = Field(default_factory=list)
