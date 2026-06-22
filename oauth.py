import token
import schema
from jose import JWTError,jwt
from datetime import datetime,timedelta
from fastapi import Depends,HTTPException,status
from fastapi.security import OAuth2PasswordBearer
from config import settings

oauth2_scheme=OAuth2PasswordBearer(tokenUrl="login") #this is the url where the user will send the login request to get the token

#provide a secret key to encode and decode the jwt token
#provide an algorithm to encode and decode the jwt token
#expires time for the jwt token
SECRET_KEY=settings.secret_key
ALGORITHM=settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES=settings.access_token_expire_minutes

def create_access_token(data:dict): #function to create access token
  to_encode=data.copy() #copying the data to encode
  expire=datetime.utcnow()+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES) #setting the expiry time for the token
  to_encode.update({"exp":expire}) #updating the data to encode with the expiry time
  encoded_jwt=jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM) #encoding the data to create the jwt token
  return encoded_jwt #returning the jwt token
  
def verify_access_token(token:str,credentials_exception): #function to verify the access token
  try:
    payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM]) #decoding the token to verify it
    id:str=payload.get("user_id") #getting the user id from the payload
    if id is None:# if user id is not found in the payload, raise an exception
      raise credentials_exception #if user id is not found in the payload, raise an exception
    token_data=schema.TokenData(id=id) #creating a token data object with the user id
  except JWTError: #if there is an error in decoding the token, raise an exception
    raise credentials_exception #if there is an error in decoding the token, raise an exception
  return token_data #returning the token data if the token is valid
  
def get_current_user(token:str=Depends(oauth2_scheme)): #function to get the current user from the token
  print("TOKEN =", token)
  credentials_exception=HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail=f"Could not validate credentials",headers={"WWW-Authenticate":"Bearer"}) #creating an exception to raise if the credentials are invalid

  return verify_access_token(token,credentials_exception) #verifying the token and returning the token data if the token is valid