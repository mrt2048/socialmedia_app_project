from fastapi import APIRouter,Depends,status,HTTPException,Response, utils
from sqlalchemy.orm import Session
from database import get_db
import schema,models,utils,oauth
from fastapi.security import OAuth2PasswordRequestForm #oAuth2PasswordRequestForm is a pydantic model that will be used to validate the request body for login

router=APIRouter(
    tags=["Authentication"]  #grouping the authentication related routes together in the documentation
)
@router.post("/login",response_model=schema.Token) #login route to authenticate the user and return a token
def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)): #user_credentials is a pydantic model that will be used to validate the request body
    user=db.query(models.User).filter(models.User.email==user_credentials.username).first()  #query the database to find the user with the given email
    if not user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=f"Invalid Credentials")
    
    
    if not utils.verify(user_credentials.password,user.password): #verify the password using bcrypt algorithm
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=f"Invalid Credentials")
    
    #create a token and return it to the user
    access_token=oauth.create_access_token(data={"user_id":user.id})
    
    return{"access_token":access_token,"token_type":"bearer"} #return a token if the user is authenticated successfully