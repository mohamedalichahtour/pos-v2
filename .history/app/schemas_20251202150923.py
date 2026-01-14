from datetime import datetime ,date
from pydantic import BaseModel
from app.enums import Gender, ContractType,AccountStatus,RoleType
from typing import List, Optional , Dict

from app.enums.matchyConditionProperty import ConditionProperty
from app.enums.matchyComparer import Comparer
from app.enums.matchyFieldType import FieldType

class OurBaseModel(BaseModel):
    class Config:
        form_attributes = True

class BaseOut(OurBaseModel):   #YELZM AY OUT yest3ml baseout hedha
    detail : str
    status_code:int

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



class MatchyCondition(OurBaseModel):
    property: ConditionProperty
    comparer: Optional[Comparer] = None
    value: int | float | str | List[str]
    custom_fail_message: Optional [str] = None


class MatchyOption(OurBaseModel):
    display_value: str
    value: Optional [str] = None
    mandatory: Optional [bool] = False 
    type: FieldType
    conditions: Optional[List[MatchyCondition]] = []

class ImportPossibleFields(OurBaseModel):
    possible_fields: List[MatchyOption] = []

class MatchyCell(OurBaseModel):
    value: str
    rowIndex: int
    columnIndex: int

class MatchyUploadEntry(OurBaseModel):
    lines: List[Dict[str, MatchyCell]] # [{cnss number: {40,1,2}, roles: {admin,1,3} } , {...} ,{empp2} ] # enou emplployee lkol en tant que dict andhom nafs l keys 
    forceUpload:Optional[bool] = False

class MatchyWrongCell(OurBaseModel):
    message: str
    rowIndex: int
    colIndex: int

class ImportResponse(BaseOut):
    errors: str
    warnings: str
    wrongCells: List[MatchyWrongCell] 

class PaginationParam(OurBaseModel):
    page_number: int = 1
    page_size: int = 10

class EmployeeListOut(BaseOut):
    list: List[EmployeeOut]
    page_number: int
    page_size: int
    total_pages: int
    total_records: int
