from fastapi import FastAPI
from sqlalchemy.orm import Session
from ..import models, schemas



app =  APIRouter(
    prefix="/employees",
    tags=["employees"],
)







app = FastAPI()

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
##################@app.get("/all", response_model=schemas.EmployeesOut)
##################def get_all(db: DbDep, pagination_param: PaginationParams, name_substr: str = None):
##################    try:
##################        employees, total_records, total_pages = get_employees(
##################            db, pagination_param, name_substr
##################        )
##################    except Exception as e:
##################        db.rollback()
##################        text = str(e)
##################        add_error(text, db)
##################        raise HTTPException(
##################            status_code=500,
##################            detail=get_error_message(text, error_keys)
##################        )
##################
##################    return Schemas.EmployeesOut(
##################        status_code=200,
##################        detail="All employees",
##################        list=[
##################            Schemas.EmployeeOut(
##################                **employee.__dict__,
##################                roles=[employee_role.role for employee_role in employee.roles]
##################            )
##################            for employee in employees
##################        ],  # to update later
##################        page_size=pagination_param.page_size,
##################        page_number=pagination_param.page_number,
##################        total_pages=total_pages,
##################        total_records=total_records,
##################    )

#@app.get("/employees/", response_model=schemas.EmployeeOut)
#def get(db: DbDep, pagination_param: PaginationParam , name_substr: str = None):
#    try:
#        employees , total_records, total_pages= get_employees(db, pagination_param, name_substr)
#    except Exception as e:
#        db.rollback()
#        text=str(e)
#        add_error(text, db)
#        raise HTTPException(status_code=500, detail=get_errorçmessage(text, error_keys))
#    return schemas.EmployeeListOut(
#        status_code= 200;
#        detail="all employees",
#        list= schemas.EmployeeOut(**employee,__dict__ , roles=[employee_role.role for employee_role in employee.roles]) for employee in employees,
#        page_number=pagination_param.page_number,
#        page_size=pagination_param.page_size,
#        total_pages= total_pages,
#        total_records= total_records
#        
