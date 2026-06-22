from typing import Optional
from typing_extensions import Annotated
from pydantic import BaseModel,EmailStr,Field
class Post(BaseModel):
    title:str                  # what a post should have
    content:str
    published: bool = True
    
class PostCreate(Post):
    pass
class UserResponse(BaseModel): #shape of model that we want to return as response when user is created
    email:EmailStr
    class Config:
        from_attributes=True #to tell pydantic that this is a sqlalchemy model and to convert it into json



#response from api class
class PostResponse(BaseModel):
    title:str
    content:str
    published: bool = True    #jetki response darkar setki deba
    id:int
    owner_id:int
    owner:UserResponse #to get the user details when we get the post details

    class Config:
        from_attributes=True #to tell pydantic that this is a sqlalchemy model and to convert it into json

class PostOut(BaseModel):
    Post: PostResponse
    votes: int
    
    class Config:
        from_attributes = True
class UserCreate(BaseModel): #creating user functionality # user can create an account with email and password
    email:EmailStr
    password:str



    class Config:
        from_attributes=True   #to tell pydantic that this is a sqlalchemy model and to convert it into json


class UserLogin(BaseModel): #user login functionality
    email:EmailStr
    password:str

class Token(BaseModel): #token that will be returned to the user after successful login
    access_token:str
    token_type:str
class TokenData(BaseModel): #token data that will be returned to the user after successful login
    id:Optional[int]=None
class Vote(BaseModel):
    post_id:int
    dir: Annotated[int, Field(le=1)]

