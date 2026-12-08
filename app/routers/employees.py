from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.core.security import get_current_user
from app.database import get_db
from app.models.employee import Employee
from app.models.user import User
from app.schemas.employee import EmployeeCreate, EmployeeUpdate, EmployeeResponse, EmployeeStatusUpdate

router = APIRouter(prefix='/employees', tags=['Employees'])


def require_employee_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != 'admin' or not current_user.workshop_id:
        raise HTTPException(status_code=403, detail='Acceso restringido a administradores del taller')
    return current_user


def find_employee(db, user, employee_id):
    employee = db.query(Employee).filter(Employee.id == employee_id, Employee.workshop_id == user.workshop_id).first()
    if employee is None:
        raise HTTPException(status_code=404, detail='Empleado no encontrado')
    return employee


def save_employee(db, employee):
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if getattr(getattr(exc.orig, 'diag', None), 'constraint_name', None) == 'uq_employee_workshop_identification':
            raise HTTPException(status_code=409, detail='Identificación ya registrada en este taller') from exc
        raise HTTPException(status_code=409, detail='No se pudo guardar el empleado por una restricción de datos') from exc
    db.refresh(employee)
    return employee


@router.post('', response_model=EmployeeResponse, status_code=201)
def create_employee(data: EmployeeCreate, db: Session = Depends(get_db), user: User = Depends(require_employee_admin)):
    employee = Employee(workshop_id=user.workshop_id, **data.model_dump())
    db.add(employee)
    return save_employee(db, employee)


@router.get('', response_model=list[EmployeeResponse])
def list_employees(active: bool | None = None, db: Session = Depends(get_db), user: User = Depends(require_employee_admin)):
    query = db.query(Employee).filter(Employee.workshop_id == user.workshop_id)
    if active is not None:
        query = query.filter(Employee.is_active == active)
    return query.order_by(Employee.last_name, Employee.first_name, Employee.id).all()


@router.get('/{employee_id}', response_model=EmployeeResponse)
def get_employee(employee_id: int, db: Session = Depends(get_db), user: User = Depends(require_employee_admin)):
    return find_employee(db, user, employee_id)


@router.put('/{employee_id}', response_model=EmployeeResponse)
def update_employee(employee_id: int, data: EmployeeUpdate, db: Session = Depends(get_db), user: User = Depends(require_employee_admin)):
    employee = find_employee(db, user, employee_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(employee, key, value)
    return save_employee(db, employee)


@router.patch('/{employee_id}/status', response_model=EmployeeResponse)
def update_employee_status(employee_id: int, data: EmployeeStatusUpdate, db: Session = Depends(get_db), user: User = Depends(require_employee_admin)):
    employee = find_employee(db, user, employee_id)
    employee.is_active = data.is_active
    return save_employee(db, employee)
