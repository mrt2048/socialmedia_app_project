#every model is a table in our db
from sqlalchemy import Boolean, ForeignKey, String,Integer,Column
from sqlalchemy.orm import relationship

from database import Base


class Post(Base): #post inheriting base
    __tablename__="posts"
    id=Column(Integer,primary_key=True,nullable=False) 
    title=Column(String,nullable=False)
    content=Column(String,nullable=False)
    published=Column(Boolean,server_default='TRUE',nullable=False)
    owner_id=Column(Integer,ForeignKey("users.id",ondelete="CASCADE"),nullable=False) #foreign key to user table
    owner=relationship("User") #relationship to user table #fetch user based on owner_id and return user details when we get post details

class User(Base):     #creating user functionality # user can create an account with email and password
    __tablename__="users"
    email=Column(String,nullable=False,unique=True)
    password=Column(String,nullable=False)
    id=Column(Integer,primary_key=True,nullable=False)
class Vote(Base):
   __tablename__="votes"
   user_id=Column(Integer,ForeignKey("users.id",ondelete="CASCADE"),primary_key=True)
   post_id=Column(Integer,ForeignKey("posts.id",ondelete="CASCADE"),primary_key=True)

   
   