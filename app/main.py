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
@app.post("/employee/",response_model=schemas.EmployeeOut)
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

options = [
    schemas.MatchyOption("First Name" ,"first_name" ,True , enums.FieldType.string),
    schemas.MatchyOption("Last Name" ,"last_name" ,True , enums.FieldType.string),
    schemas.MatchyOption("Email" ,"email" ,True , enums.FieldType.string , [
        schemas.MatchyCondition(enums.ConditionProperty.regex, enums.Comparer.e,"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"),    ]),
    schemas.MatchyOption("Password" ,"password" ,True , enums.FieldType.string),
    schemas.MatchyOption("Number" ,"number" ,True , enums.FieldType.integer),
    schemas.MatchyOption("Birth Date" ,"birth_date" ,False , enums.FieldType.string),
    schemas.MatchyOption("Cnss Number" ,"cnss_number" ,False , enums.FieldType.string),
    schemas.MatchyOption("Contract Type", "contract_type",False , enums.FieldType.string, [
        schemas.MatchyCondition(enums.ConditionProperty.value , enums.Comparer._in , enums.ContractType.getPossibleValues())
    ]),
    schemas.MatchyOption("Gender", "gender",False , enums.FieldType.string, [
        schemas.MatchyCondition(enums.ConditionProperty.value , enums.Comparer._in , enums.Gender.getPossibleValues())
    ]),
    
    schemas.MatchyOption("Roles", "employee_roles",False , enums.FieldType.string),
    schemas.MatchyOption("Phone Number" ,"phone_number" ,False , enums.FieldType.string , [
        schemas.MatchyCondition(enums.ConditionProperty.regex, enums.Comparer.e,"^(?:\+216|00216)[ \-\.]?\d{8}$"),])
]

fields_check = {# field to validate :(function to validate field , custom fail message or True if no custom message)
    "email": (lambda employee,field: is_valid_email(field), "Wrong mail format"),
    "gender": (lambda employee,field: enums.Gender.is_valid_enum_value(field), f"Possible values are : {enums.Gender.getPossibleValues()}"),
    "contract_type": (lambda employee,field: enums.ContractType.is_valid_enum_value(field), f"Possible values are : {enums.ContractType.getPossibleValues()}"),
    "number": (lambda employee,field: is_positive_int(field), "Number must be a positive integer >= 0"),
    "birth_date": (lambda employee,field: is_valid_date(field), "Birth date must be in format dd-MM-yyyy"),
    "cnss_number": (lambda employee, field: is_valid_cnss_number(field), "it should be 8 digits - 2 digis=ts and its mandatory for cdi cdd"),
   "phone_number": (lambda employee,field: is_valid_phone_number(field), "Phone number must be in format +216XXXXXXXX  8 digits"),
   "employee_roles": (lambda employee,field: are_roles_valid(field),f"Possible values are : {enums.RoleType.getPossibleValues()}"),
   }

@app.post("/employees/import")
def importEmployees():
    pass

@app.get("/employees/possibleImportFields")
def getPossibleFields(db: Session = Depends(get_db)):
    return schemas.ImportPossibleFields(
        possible_fields= options,
    )

