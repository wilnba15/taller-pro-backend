from sqlalchemy import Boolean, CheckConstraint, Column, Date, DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint, true
from sqlalchemy.sql import func
from app.database import Base


class Employee(Base):
    __tablename__ = 'employees'
    __table_args__ = (
        UniqueConstraint('workshop_id', 'identification', name='uq_employee_workshop_identification'),
        CheckConstraint('monthly_salary >= 0', name='ck_employee_salary'),
        CheckConstraint('labor_commission_pct BETWEEN 0 AND 100', name='ck_employee_labor_pct'),
        CheckConstraint('parts_commission_pct BETWEEN 0 AND 100', name='ck_employee_parts_pct'),
    )

    id = Column(Integer, primary_key=True, index=True)
    workshop_id = Column(Integer, ForeignKey('workshops.id'), nullable=False, index=True)
    identification = Column(String(20), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=True)
    position = Column(String(80), nullable=False)
    hire_date = Column(Date, nullable=False)
    monthly_salary = Column(Numeric(12, 2), nullable=False, default=0, server_default='0')
    labor_commission_pct = Column(Numeric(5, 2), nullable=False, default=0, server_default='0')
    parts_commission_pct = Column(Numeric(5, 2), nullable=False, default=0, server_default='0')
    is_active = Column(Boolean, nullable=False, default=True, server_default=true())
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
