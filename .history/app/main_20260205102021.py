from email.mime import message
from time import timezone
from typing import Annotated
import uuid
from fastapi import Depends, FastAPI, HTTPException, Header ,status , BackgroundTasks
from fastapi.security import OAuth2PasswordBearer , OAuth2PasswordRequestForm
import jwt
from jwt.exceptions import InvalidTokenError


from sqlalchemy.orm import Session 

from app.routers import employee

from .database import SessionLocal
from . import schemas ,models, crud ,emailUtil,enums
from passlib.context import CryptContext

from datetime import datetime, timedelta
import re
from fastapi import APIRouter,FastAPI
from sqlalchemy.orm import Session
#rom app.external_services import emailServices
from app.crud import add_error
from app import models, schemas
from fastapi.middleware.cors import CORSMiddleware


from pydantic import BaseModel



#async def verify_token(x_token: Annotated[str, Header()]):
#    pass
#    #if x_token != "fake-super-secret-token":
#    #    raise HTTPException(status_code=400, detail="X-Token header invalid")
#
#
#async def verify_key(x_key: Annotated[str, Header()]):
#    if x_key != "fake-super-secret-key":
#        pass
#    #    raise HTTPException(status_code=400, detail="X-Key header invalid")
#    #return x_key


app = FastAPI()



class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None


class User(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    disabled: bool | None = None


class UserInDB(User):
    hashed_password: str
#dependencies=[Depends(verify_token), Depends(verify_key)]
# fixme : please use specific origins 


# move them to .env later
SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)


fake_users_db = {
    "johndoe": {
        "username": "johndoe",
        "full_name": "John Doe",
        "email": "johndoe@example.com",
        "hashed_password": "$argon2id$v=19$m=65536,t=3,p=4$wagCPXjifgvUFBzq4hqe3w$CYaIb8sB+wtD+Vu/P4uod1+Qof8h+1g7bbDlBID48Rc",
        "disabled": False,
    }
}

def get_user(db, username: str):
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)


def authenticate_user(fake_db, username: str, password: str):
    user = get_user(fake_db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except InvalidTokenError:
        raise credentials_exception
    user = get_user(fake_users_db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


@app.post("/token")
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    user = authenticate_user(fake_users_db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")


@app.get("/users/me/")
async def read_users_me(
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> User:
    return current_user


@app.get("/users/me/items/")
async def read_own_items(
    current_user: Annotated[User, Depends(get_current_active_user)],
):
    return [{"item_id": "Foo", "owner": current_user.username}]








#........................................................................
      #c'est bon mmaadech nestaamlou f fake db hedha lkol itir !
#def fake_hash_password(password: str):
#    return "fakehashed" + password
#
#
#fake_users_db = {
#    "medali": {
#        "username": "medali",
#        "full_name": "John Doe",
#        "email": "medali@example.com",
#        "hashed_password": "fakehashedsecret",
#        "disabled": False,
#    },
#    "alice": {
#        "username": "alice",
#        "full_name": "Alice Wonderson",
#        "email": "alice@example.com",
#        "hashed_password": "fakehashedsecret2",
#        "disabled": True,
#    },
#}
#........................................................................

class User(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    disabled: bool | None = None


class UserInDB(User):
    hashed_password: str


def get_user(db, username: str):
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)


def fake_decode_token(token):
    # This doesn't provide any security at all
    # Check the next version
    user = get_user(fake_users_db, token)
    return user


async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    user = fake_decode_token(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


@app.post("/token")
async def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user_dict = fake_users_db.get(form_data.username)
    if not user_dict:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    user = UserInDB(**user_dict)
    hashed_password = fake_hash_password(form_data.password)
    if not hashed_password == user.hashed_password:
        raise HTTPException(status_code=400, detail="Incorrect username or password")

    return {"access_token": user.username, "token_type": "bearer"}


@app.get("/users/me")
async def read_users_me(
    current_user: Annotated[User, Depends(get_current_active_user)],
):
    return current_user

########




@app.get("/items/")
async def read_items(token: Annotated[str, Depends(oauth2_scheme)]):
    return {"token": token}







app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


#def pagination_params(skip: int = 0, limit: int = 10):
#    return {"skip": skip, "limit": limit}

class pagination_params:
    def __init__(self, q: str | None = None, skip: int = 0, limit: int = 100):
        self.q = q
        self.skip = skip
        self.limit = limit




# Dependency
def get_db():
    db= SessionLocal()
    try:
        a = 5
        yield db
    finally:
        b = 6 
        db.close()




class mohamedali:
    def __init__(self,name):
        self.name = name



PaginationDep = Annotated[pagination_params, Depends(pagination_params)]     
DbDep = Annotated[Session, Depends(get_db)]




@app.get("/employee/")
def get_all(db: DbDep, pagination_params: PaginationDep):
        x = 6
        mohamedali ="abcd"
        #pagination_params.limit best practice ...tnajm t3aytelha ka autocomplit...
        return db.query(models.Employee).all()

#def get_all_products(db:DbDep, pagination_params: PaginationDep, key: Annotated[str, Depends(verify_key)]):
#        return db.query(models.Product).all()
#        
#        #async def common_parameters(q: str | None = None, skip: int = 0, limit: int = 100):
#    #return {"q": q, "skip": skip, "limit": limit}





@app.get("/")
async def root():
    return await emailUtil.simple_send(["m@yopmail.com"],{
    "first_name" : "aaa",
    "last_name" : "vvv"   
    })


#@app.get("/employees")
#def get_all(db: DbDep ):
#    pass

@app.post("/employee/",response_model=schemas.EmployeeOut)
async def create_user(employee: schemas.EmployeeCreate,db:Session = Depends(get_db)):
    if employee.password != employee.confirm_password:
        raise HTTPException(status_code=400 ,detail="Password must match!")
    #db_employee = crud.get_by_email(db , email= employee.email)
    #if db_employee:
    #    raise HTTPException(status_code=400 ,detail="Email already registred")           hedhi tna7at ..twali tetchecki directement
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


email_regex= r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

cnss_regex= r'^\d{8}-\d{2}$'
phone_number_regex= r'^\d{8}$'

mandatory_fields = {
    "first_name" :"First Name",
    "last_name" : "Last Name",
    "email" : "Email",
    "number" : "Number",
    "contract_type" : "Contract Type",
    "gender" : "Gender",
    "employee_roles" : "Roles",
    }
optional_fields = {
    "birth_date" : "Birth Date",
    "address" : "Address",
    "phone_number" : "Phone Number",
    }
mandatory_with_condition = {
    "cnss_number" : ("CNSS Number" , lambda employee: isCdiOrCdd(employee)),
    }


possible_fields = {
    **mandatory_fields, 
    **optional_fields,
    **mandatory_with_condition,
}

unique_fields = {
    "email": models.Employee.email,
    "number":  models.Employee.number,
}

options = [
    schemas.MatchyOption( display_value= mandatory_fields["first_name"] , value="first_name" ,mandatory=True , type=enums.FieldType.string),
    schemas.MatchyOption( display_value= mandatory_fields["last_name"] ,value="last_name" ,mandatory=True , type=enums.FieldType.string),
    schemas.MatchyOption( display_value= mandatory_fields["email"] ,value="email" ,mandatory=True , type=enums.FieldType.string ,conditions= [
        schemas.MatchyCondition(property=enums.ConditionProperty.regex, comparer=enums.Comparer.e,value=email_regex),    ]),
    schemas.MatchyOption(display_value= mandatory_fields["number"] ,value="number" ,mandatory=True , type=enums.FieldType.integer),
    schemas.MatchyOption(display_value= optional_fields["birth_date"] ,value="birth_date" ,mandatory=False , type=enums.FieldType.string),
    schemas.MatchyOption(display_value= optional_fields["address"] ,value="address" ,mandatory=False , type=enums.FieldType.string),
    schemas.MatchyOption(display_value= mandatory_with_condition["cnss_number"][0], value="cnss_number",mandatory=False , type=enums.FieldType.string,conditions= [
        schemas.MatchyCondition(property=enums.ConditionProperty.regex , comparer=enums.Comparer.e , value=cnss_regex)
    ]),
    schemas.MatchyOption(display_value= mandatory_fields["contract_type"],value= "contract_type",mandatory=True , type=enums.FieldType.string,conditions= [
        schemas.MatchyCondition(property=enums.ConditionProperty.value , comparer=enums.Comparer._in , value=enums.ContractType.getPossibleValues())
    ]),
    schemas.MatchyOption( display_value= mandatory_fields["gender"], value="gender",mandatory=True , type=enums.FieldType.string, conditions=[
        schemas.MatchyCondition(property=enums.ConditionProperty.value , comparer=enums.Comparer._in , value=enums.Gender.getPossibleValues())
    ]),
    
    schemas.MatchyOption(display_value= mandatory_fields["employee_roles"], value="employee_roles",mandatory=True , type=enums.FieldType.string),
    schemas.MatchyOption(display_value= optional_fields["phone_number"] ,value="phone_number" ,mandatory=False , type=enums.FieldType.string ,conditions= [
        schemas.MatchyCondition(property=enums.ConditionProperty.regex, comparer=enums.Comparer.e,value=phone_number_regex),])
]

def is_regex_matched(pattern, field):
    return field if re.match(pattern , field) else None  # netcheckinw itha worining nkhaliwha non ,idha error (mandatory) -> error 
# fix me  : move later top utils file 
def is_valid_email(field: str):
    return field if is_regex_matched(email_regex, field) else None

def is_positive_int (field: str): 
    try:
        res = int(field)
    except:
        return None 
    return res if res >= 0  else None

def is_valid_date(field: str):
    try:
        obj = datetime.strptime(field,'%d/''%m/%y')
        return obj.isoformat()
    except:
        return None
    
def isCdiOrCdd(employee):
    return employee["contract_type"].value in [enums.ContractType.Cdi, enums.ContractType.Cdd]

def is_valid_cnss_number(field):
    return field if is_regex_matched(cnss_regex , field) else None
    #idha mch shih ama contract type mch cdi , cdd => warning
    #=> error 
def is_valid_phone_number(field):
    return field if is_regex_matched(phone_number_regex , field) else None

def are_roles_valid(field) :
    #admin ,  ' 7at espace'venDor 
    res = []
    for roles_name in field.split(","):
        val= enums.RoleType.is_valid_enum_value(roles_name)
        if not val:
            return None
        res.append(val)
    return res # [enums.RoleType.Admin , enums.RoleType.Vendor]





fields_check = {# field to validate :(function to validate field , custom fail message or True if no custom message)
    "email": (lambda field: is_valid_email(field), "Wrong mail format"),
    "gender": (lambda field: enums.Gender.is_valid_enum_value(field), f"Possible values are : {enums.Gender.getPossibleValues()}"),
    "contract_type": (lambda field: enums.ContractType.is_valid_enum_value(field), f"Possible values are : {enums.ContractType.getPossibleValues()}"),
    "number": (lambda field: is_positive_int(field), "Number must be a positive integer >= 0"),
    "birth_date": (lambda field: is_valid_date(field), "Birth date must be in format dd-MM-yyyy"),
    "cnss_number": (lambda field: is_valid_cnss_number(field), "it should be 8 digits - 2 digis=ts and its mandatory for cdi cdd"),
   "phone_number": (lambda field: is_valid_phone_number(field), "Phone number must be in format +216XXXXXXXX  8 digits"),
   "employee_roles": (lambda field: are_roles_valid(field),f"Possible values are : {enums.RoleType.getPossibleValues()}"),
   }
def is_field_mandatory(employee , field):
    return field in mandatory_fields or (field in mandatory_with_condition and mandatory_with_condition[field][1](employee))

# emplyee wehed 
def validate_employee_data(employee):
    errors=[]
    Warnings =[]
    wrong_cells = [] # bech nraj3ouhom lel matchy ylawanhom bel ahmer 
    employee_to_add = { field: cell.value for field , cell in employee.items() }

    for field in possible_fields:
        if field  not in employee:
            if is_field_mandatory(employee, field):
                errors.append(f"{possible_fields[field]} is mandatory but missing ")
            continue

        cell = employee[field]
        employee_to_add[field] = employee_to_add[field].strip()

        if employee_to_add[field] =='': #birth date may be optional =""
            if is_field_mandatory(employee, field):
                msg = f"{possible_fields[field][0]} is mandatory but missing "
                errors.append(msg)
                wrong_cells.append(schemas.MatchyWrongCell(message=msg, rowIndex=cell.rowIndex, colIndex=cell.colIndex))
            else:
                employee_to_add[field] = None
        elif field in fields_check:
            converted_val = fields_check[field][0](employee_to_add[field])
            if converted_val is None: # aleh mamltch if not converted_val  khater ken je 3ana type bool force ==> false valid value , in >= 0 converted_value = 0
                msg = fields_check[field][1]
                (errors  if is_field_mandatory(employee, field) else Warnings).append(msg)
                wrong_cells.append(schemas.MatchyWrongCell(message=msg, rowIndex=cell.rowIndex, colIndex=cell.colIndex))
            else:
                employee_to_add[field] = converted_val
    return (errors , Warnings , wrong_cells, employee_to_add )

def valid_employees_data_and_upload(employees:list, force_upload: bool, backgroundTasks: BackgroundTasks, db:Session = Depends(get_db)):
    #try:
         
        errors = []
        warnings = []
        wrong_cells = []
        employees_to_add = [] # bech nesta3mlouha fel batch mbaed , bech nlemou data lkol w nsobou fard mara
        roles_par_email = {}  # bech nraj3ouhom lel matchy ylawanhom bel ahmer
        
        roles=[]    
        for line, employee in enumerate(employees): # for i in range (len (employees))  line = i , employee = employees[i]
            emp_errors , emp_warnings , emp_wrong_cells, emp = validate_employee_data(employee)
            if emp_errors:
                msg=('\n').join(emp_errors)
                errors.append(f"\nLine {line +1} :\n{msg}")
            if emp_warnings:
                msg=('\n').join(emp_warnings)
                warnings.append(f"\nLine {line +1} :\n{msg}")
            if emp_wrong_cells:
               wrong_cells.extend(emp_wrong_cells)  


            roles_par_email[emp.get("email")] = emp.pop("employee_roles",[])   #email unique
            emp['password'] = uuid.uuid1()
            employees_to_add.append(models.Employee(**emp))
            
            


        for field in unique_fields:
            values = set()
            for line , employee in enumerate(employees):
                cell = employee.get (field)
                val = cell.value.strip()
                if val == '':   # if its mandatory email and number were already checked in fields check
                    continue
                
                if val in values:
                    msg= f"{possible_fields[field]} should be unique . but this value exist more than one time in the field "
                    (errors if is_field_mandatory(employee, field) else warnings).append(msg)
                    wrong_cells.append(schemas.MatchyWrongCell(message=msg, rowIndex=cell.rowIndex, colIndex=cell.colIndex))
                else:
                    values.add(val) 

                    
            duplicated_vals =db.query(unique_fields[field]).filter(unique_fields[field] .in_(values)).all()
            duplicated_vals = {str(val[0])  for val in duplicated_vals}
            if duplicated_vals:
                msg=f"{possible_fields[field]} should be unique.  {(', ').join(duplicated_vals)} already exist in database"
                (errors if is_field_mandatory(employee, field) else warnings).append(msg)
                for employee in employees:
                    cell = employee.get (field)
                    val = cell.value.strip()

                    if val in duplicated_vals:
                        wrong_cells.append(schemas.MatchyWrongCell(message=f"{possible_fields[field]} should be unique.  {val} already exist in database", rowIndex=cell.rowIndex, colIndex=cell.colIndex))     


        if errors or warnings and not force_upload:  # oumourou el force mayet3adech idha errors w yet3ada idha wornings ama lezm force upload = true
            return schemas.ImportResponse(
                errors=('\n').join(errors),
                warnings=('\n').join(warnings),
                wrongCells= wrong_cells,
                detail="something went wrong",
                status_code=400,
            )  
        #exercice add 
        #add all vs nektbou lquery wahadna ama rod belk w hawl estaml l orm le max 
        #n7ebou narfou role kol user baed maysirlou add     
        db.add_all(employees_to_add)
        db.flush() # field id fih value  , email mawjoud 
        # case 1 :imagine employees lost their order 
        employee_roles =[]
        for emp in employees_to_add:
            for role in roles_par_email[emp.email]:
                employee_roles.append(models.EmployeeRole(employee_id= emp.id, role=role))

        db.add_all(employee_roles)
        db.flush()

        activation_codes_to_add =[]
        email_data = []
        for emp in employees_to_add:
            token = uuid.uuid1()
            activation_code = models.AccountActivation(employee_id=emp.id,email = emp.email,status=enums.TokenStatus.Pending,token=token)
            activation_codes_to_add.append(activation_code)
            email_data.append(([emp.email],{
                'name': emp.first_name,
                'code': token,
                'psw': emp.password,
            }))
        
        db.add_all(activation_codes_to_add)
        

        # choice1: wait for the sending (tasks time , in case problem , we rollback all transactions )
            
        for email_datum in email_data:
            backgroundTasks.add_task(emailUtil.simple_send, email_datum[0], email_datum[1])


        #choice 2: do it using background tasks ( if failed no problem , add btn we haven't received mail yet? send again  )
        db.commit()
             

        #db.commit() idha mayhemkch fl mail teb3ath wala le wnzidou bouton f web bch inajm yekhou mail idha majehouch 
            #db.refresh(activation_code)

            #send confirmation email
        #db.add_all([[models.EmployeeRole(employee_id= emp.id, role=role) for role in roles_par_email[emp.email]] for emp in employees_to_add])
        #db.commit()

    #except Exception as e:
    #    db.rollback()
    #    text=str(e)
    #    add_error(text,db)
    #    raise HTTPException(status_code=500 ,detail=get_error_message(text))

        return schemas.ImportResponse(
            detail="file uploaded successfully",
            status_code=201
        ) 

def add_error(text ,db):
    try:
        db.add(models.Error(
            text=text
            ))
        db.commit()

    except Exception as e:
        raise HTTPException(status_code=500 ,detail="something went wrong ")
    

error_keys = {
    "employee_roles_employee_id_fkey" :"No Employee with this id",
    "employee_roles_pkey":"No Employee Role with this id",
    "ck_employees_cnss_number":"It should be in the format XXXXXXXX-XX where X is a digit.",
    "employees_email_key":"Email already used ",
    "employees_pkey":"No Employee with this id",
}
def get_error_message(error_message):
    for error_key in error_keys:
        if error_key in error_message:
            return error_keys[error_key] 

    return "something went wrong"










@app.post("/employees/import")
def importEmployees():
    pass

@app.get("/employees/possibleFields")
def getPossibleFields(db: Session = Depends(get_db)):
    return schemas.ImportPossibleFields(
        possible_fields= options,
    )

@app.post ("/employees/test")
async def upload(entry: schemas.MatchyUploadEntry,backgroundTasks: BackgroundTasks, db: Session = Depends (get_db)):
    employees= entry.lines
    if not employees: #front lezmou ygeri enou fama au moins ligne 
        raise HTTPException(status_code=400, detail="Nothing to do , empty file")
    
    
    missing_mandatory_fields = set(mandatory_fields.keys()) - employees[0].keys()  # 3tina thika f matchy eli input valid 
    if missing_mandatory_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Missing mandatory fields : {(', ').join([mandatory_fields[field] for field in missing_mandatory_fields]) }"
        )
    
    return valid_employees_data_and_upload(employees, entry.forceUpload ,backgroundTasks, db)

    

#@app.get("/employees/", response_model=schemas.EmployeeOut)
#def get(db: DbDep, pagination_param: schemas.PaginationParam , name_substr: str = None):
#    try:
#        employees , total_records, total_pages= get_employees(db, pagination_param, name_substr)
#    except Exception as e:
#        db.rollback()
#        text=str(e)
#        add_error(text, db)
#        raise HTTPException(status_code=500, detail=get_error_message(text, error_keys))
#    return schemas.EmployeeListOut(
#        status_code= 200 ,
#        detail="all employees",
#        list = [schemas.EmployeeOut(**employee.__dict__ , roles=[employee_role.role for employee_role in employee.roles]) for employee in employees],
#        page_number=pagination_param.page_number,
#        page_size=pagination_param.page_size,
#        total_pages= total_pages,
#        total_records= total_records )

