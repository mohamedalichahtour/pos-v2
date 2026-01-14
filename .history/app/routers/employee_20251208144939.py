from http.client import HTTPException
from fastapi import APIRouter,FastAPI
from sqlalchemy.orm import Session
#rom app.external_services import emailServices
from app.crud import add_error, get_error_message
from app.main import DbDep
from ..import models, schemas

app = APIRouter(
    prefix="/employee",
    tags=["Employee"],
)

error_keys = {
    "employee_roles_employee_id_fkey" :"No Employee with this id",
    "employee_roles_pkey":"No Employee Role with this id",
    "ck_employees_cnss_number":"It should be in the format XXXXXXXX-XX where X is a digit.",
    "employees_email_key":"Email already used ",
    "employees_pkey":"No Employee with this id",
}

def get(db:Session ,id:int ):
    return db.query(models.Employee).filter(models.Employee.id == id).first()

def get_by_email(db:Session ,email:str):
    return db.query(models.Employee).filter(models.Employee.email == email).first()

def get_all(db:Session ,skip:int = 0, limit: int= 100):
    return db.query(models.Employee).offset(skip).limit(limit).all()

def add(db:Session , employee:schemas.EmployeeCreate):
    #fix me later when reading about security in fastapi
    fake_hashed_password= employee.password + "notreallyhashed"
    #fil moment hedha db_model  3andha id = null
    db_employee = models.Employee(**employee.model_dump(),hash_password=fake_hashed_password)
    db.add(db_employee)
    db.commit() #tsajil f db commt vs flush 
    db.refresh(db_employee)  # baed refrech db 3tat id ll employee kif namolou refresh we get the id
    return employee

def get_employees(db, pagination_param, name_substr=None):
    raise NotImplementedError


@app.get("/all", response_model=schemas.EmployeeOut)
def get(db: Session, pagination_param: schemas.PaginationParam , name_substr: str = None): # type: ignore
    try:
        employees , total_records, total_pages= get_employees(db, pagination_param, name_substr)
    except Exception as e:
        db.rollback()
        text=str(e)
        add_error(text, db)
        raise HTTPException(status_code=500, detail=get_error_message(text, error_keys))
    return schemas.EmployeeListOut(
        status_code= 200,
        detail="all employees",
        list= [schemas.EmployeeOut(**employee.__dict__ , roles=[employee_role.role for employee_role in employee.roles]) for employee in employees],
        page_number=pagination_param.page_number,
        page_size=pagination_param.page_size,
        total_pages= total_pages,
        total_records= total_records
          )



@app.get("/employees/", response_model=schemas.EmployeeOut)
def get(db: DbDep, pagination_param: schemas.PaginationParam , name_substr: str = None):
    try:
        employees , total_records, total_pages= get_employees(db, pagination_param, name_substr)
    except Exception as e:
        db.rollback()
        text=str(e)
        add_error(text, db)
        raise HTTPException(status_code=500, detail=get_error_message(text, error_keys))
    return schemas.EmployeeListOut(
        status_code= 200,
        detail="all employees",
        list= [schemas.EmployeeOut(**employee.__dict__ , roles=[employee_role.role for employee_role in employee.roles]) for employee in employees],
        page_number=pagination_param.page_number,
        page_size=pagination_param.page_size,
        total_pages= total_pages,
        total_records= total_records
    )
