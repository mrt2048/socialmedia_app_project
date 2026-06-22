#will store utility functions here like hashing password, verifying password, creating access token, verifying access token etc
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto") #telling passlib to use bcrypt hashing algorithm to hash password
def hash(password:str):
    return pwd_context.hash(password) #hashing the password using bcrypt algorithm

def verify(plain_password,hashed_password):
    return pwd_context.verify(plain_password,hashed_password) #verifying the password using bcrypt algorithm