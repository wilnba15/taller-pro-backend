from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Identification = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Phone = Annotated[str, StringConstraints(strip_whitespace=True, max_length=20)]
Position = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
Salary = Annotated[Decimal, Field(ge=0, max_digits=12, decimal_places=2)]
Commission = Annotated[Decimal, Field(ge=0, le=100, max_digits=5, decimal_places=2)]


class EmployeeBase(BaseModel):
    model_config = ConfigDict(extra='forbid')

    identification: Identification
    first_name: Name
    last_name: Name
    phone: Phone | None = None
    position: Position
    hire_date: date
    monthly_salary: Salary = Decimal('0.00')
    labor_commission_pct: Commission = Decimal('0.00')
    parts_commission_pct: Commission = Decimal('0.00')


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(EmployeeBase):
    pass


class EmployeeStatusUpdate(BaseModel):
    model_config = ConfigDict(extra='forbid')

    is_active: bool


class EmployeeResponse(EmployeeBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    workshop_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
