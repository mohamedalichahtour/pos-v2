from datetime import datetime ,date
from pydantic import BaseModel
from app.enums import Gender, ContractType,AccountStatus,RoleType
from typing import List

class OurBaseModel(BaseModel):
    class Config:
        orm_model = True


class EmployeeBase(OurBaseModel):

    first_name : str
    last_name : str
    email : str
    number : int
    birth_date : date
    address : str | None = None
    cnss_number: str | None = None
    contract_type : ContractType
    gender : Gender
    roles : List[RoleType]
    phone_number : str | None = None

class EmployeeCreate (EmployeeBase):
    password : str | None = None
    confirm_password : str | None = None



class EmployeeOut(EmployeeBase):
    id: int
    created_on: datetime


class ConfirmAccount(OurBaseModel):
    confirmation_code :str

class BaseOut(OurBaseModel):
    detail : str
    status_code:int
    