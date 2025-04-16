from fastapi import Depends, FastAPI, HTTPException ,status

from sqlalchemy.orm import Session

from .database import SessionLocal
from . import schemas ,models, crud ,emailUtil,enums
from datetime import datetime

app = FastAPI()

# Dependency
def get_db():
    db= SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
async def root():
    return await emailUtil.simple_send(["m@yopmail.com"],{
    "first_name" : "aaa",
    "last_name" : "vvv"   
    }
    )
@app.post("/emplopyee/",response_model=schemas.EmployeeOut)
async def create_user(employee: schemas.EmployeeCreate,db:Session = Depends(get_db)):
    if employee.password != employee.confirm_password:
        raise HTTPException(status_code=400 ,detail="Password must match!")
    db_employee = crud.get_by_email(db , email= employee.email)
    if db_employee:
        raise HTTPException(status_code=400 ,detail="Email already registred")
    return await crud.add(db=db,employee=employee)

@app.patch("/employee",response_model=schemas.BaseOut)
def confirm_account(ConfirmAccountInput: schemas.ConfirmAccount,db:Session = Depends(get_db)):
    confirmation_code = crud.get_confirmation_code(db,ConfirmAccountInput.confirmation_code)
    if not confirmation_code:
        raise HTTPException(status_code=400, detail="token does not exist") 
    if confirmation_code.status == enums.TokenStatus.Used:
        raise HTTPException(status_code=400, detail="token already used") 
    diff = (datetime.now() - confirmation_code.created_on).seconds

    if diff >3600:  
        raise HTTPException(status_code=400, detail="token expired")
    
    db.query(models.Employee).filter (models.Employee.id ==confirmation_code.employee_id).\
    update({models.Employee.account_status:enums.AccountStatus.Active},synchronize_session=False)

    db.commit()

    db.query(models.AccountActivation).filter (models.AccountActivation.id == confirmation_code.id).\
    update({models.AccountActivation:enums.TokenStatus.Used},synchronize_session=False)
    db.commit()
    
    return schemas.BaseOut(
        detail="Account confirmed",
        status_code=status.HTTP_200_OK
    )