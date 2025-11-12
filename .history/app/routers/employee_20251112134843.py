from sqlalchemy.orm import Session
from ..import models, schemas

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

@app.get("/employees/", response_model=List[schemas.EmployeeOut])


