from fastapi import HTTPException
from sqlalchemy.orm import Session
import uuid
from app import models, schemas,emailUtil,enums


def get_confirmation_code(db:Session ,code:str):
    return db.query(models.AccountActivation).filter(models.AccountActivation.token == code).first()

def get(db:Session ,id:int):
    return db.query(models.Employee).filter(models.Employee.id == id).first()

def get_by_email(db:Session ,email:int):
    return db.query(models.Employee).filter(models.Employee.email == email).first()



def get_all(db:Session ,skip:int = 0, limit: int= 100):
    return db.query(models.Employee).offset(skip).limit(limit).all()

error_keys = {
    "employee_roles_employee_id_fkey" :"No Employee with this id",
    "employee_roles_pkey":"No Employee Role with this id",
    "ck_employees_cnss_number":"It should be in the format XXXXXXXX-XX where X is a digit.",
    "employees_email_keys":"Email already used ",
    "employees_pkey":"No Employee with this id",
}
def get_error_message(error_message):
    for error_key in error_keys:
        if error_key in error_message:
            return error_keys[error_key] 

    return "something went wrong"


async def add(db:Session ,  employee:schemas.EmployeeCreate):
    try:    
        # fix me later when reading about security in fastapi
        not_hashed_psw= employee.password
        employee.password=employee.password + "notreallyhashed"
        # fl moment hedha db model andha id = null
        employee_data =employee.model_dump()
        employee_data.pop('confirm_password')
        roles = employee_data.pop('roles')

        #add employee
        db_employee = models.Employee(**employee_data)
        db.add(db_employee) # its pending  , nothing in db
        # autoflush =True par defautr , yzid f session w toul yeflushi f db , in memory : in python level 
        db.flush() #( kenet commit ) tsajil change fi db commit vs flush (retunrned an id)
        #db.refresh(db_employee) # baed refresh db 3tat id ll employee kif namolou refresh we get the id (((((zeyda tal3et )))))

        #print (x) # tayèet system

        #zedt employee f db  w laken la zedt roles ,confirmi code , lab3atht mail 
        #addit employee  m3alm 
        # la zemna tari9a idha hajety lie bb3adhhom wala wahd afihom fechlet , lezm eli amlneh lkol itih feml me (partial sucess )
        #rollback flush  commit session add refresh  

        ## add employee roles
        #for role in roles :
        #    db_role =models.EmployeeRole(role = role , employee_id=db_employee.id)
        #    db.add(db_role)
        #    db.commit()
        #    db.refresh(db_role)
        db.add_all([models.EmployeeRole(role = role , employee_id=db_employee.id)for role in roles])
        # add confirmation code fl base de données 
        activation_code = models.AccountActivation(employee_id=db_employee.id,email = db_employee.email,status=enums.TokenStatus.Pending,token=uuid.uuid1())
        db.add(activation_code)
        #db.commit() idha mayhemkch fl mail teb3ath wala le wnzidou bouton f web bch inajm yekhou mail idha majehouch 
        #db.refresh(activation_code)

        # send confirmation email
        await emailUtil.simple_send([db_employee.email],{
            'name':db_employee.first_name,
            'code':activation_code.token,
            'psw':not_hashed_psw,
        })
        db.commit() # idha product owner ichoun enoiu mail yelzm yousel
    except Exception as e:
        db.rollback()
        print()
        #EX1: 
        #tkhayel andek customers , jek client  f tel (andek service support ) 9alek rani hawelt nzid userwjetni err hedhi 
        #chouflihal /// chtaaml enti houni ?? li howa ena salek lwehlin  
        
        #Ex2:
        """  cnss number regex ck_employee_cnss_number string...
            DETAIL  
            aleh nraj3ou something went wrong wahna narfou eli something howa regex cnss number ghalet
            hint  taarf esm el constraint
            print(e) e contail all details 
        """
        raise HTTPException(status_code=500 ,detail=get_error_message(str(e)))



    return schemas.EmployeeOut(**db_employee.__dict__)








