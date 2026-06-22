#path operation functions related to user will be here like creating user, getting user by id etc
import models, schema, utils
from database import get_db
from fastapi import FastAPI,status,Response,HTTPException,Depends,APIRouter
from sqlalchemy.orm import Session


router=APIRouter(
    tags=["Users"]  #grouping the user related routes together in the documentation
)




@router.post("/users",status_code=status.HTTP_201_CREATED)
def create_user(user:schema.UserCreate,db:Session=Depends(get_db)):
    hashed_password=utils.hash(user.password) #hashing the password using bcrypt algorithm
    user.password=hashed_password #updating the password in the user object with the hashed password

    new_user=models.User(email=user.email,password=user.password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.get("/users/{id}",response_model=schema.UserResponse) #this is to get user by id and return email as response and not password
def get_user(id:int,db:Session=Depends(get_db)):
    user=db.query(models.User).filter(models.User.id==id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"user with id {id} doesn't exist")
    return user