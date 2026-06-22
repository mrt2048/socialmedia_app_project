#path operation functions related to post will be here like creating post, getting post by id etc
import oauth
import models, schema 
from database import get_db
from fastapi import FastAPI,status,Response,HTTPException,Depends,APIRouter
from sqlalchemy.orm import Session
from typing import List,Optional
from sqlalchemy import func


router=APIRouter(
    tags=["Posts"]  #grouping the post related routes together in the documentation
)





#@router.get("/getposts",response_model=list[schema.PostResponse]) #getallposts
#def get_posts():                                              #response model is a list of postresponse pydantic model
    #cursor.execute("select * from posts")
    #posts = cursor.fetchall()
    #print(posts)
    #return posts  # getting list of posts from db and returning it as response to api call
@router.get("/getposts", response_model=list[schema.PostOut])
def get_posts(db: Session = Depends(get_db),get_current_user: int = Depends(oauth.get_current_user), limit: int=8, skip: int=0, search: Optional[str] = ""): #get_current_user is a dependency . like a user has to be logged in to get the posts
    posts = db.query(models.Post).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()     #query parameters                                                          #same applied in update,delete,getpostsbyid,createpost
    results=db.query(models.Post,func.count(models.Vote.post_id).label("votes")).join(models.Vote,models.Vote.post_id==models.Post.id,isouter=True).group_by(models.Post.id).all()
    return results
    #return posts



@router.post("/createpost",status_code=status.HTTP_201_CREATED,response_model=schema.PostResponse) #normal method
def create_posts(post:schema.PostCreate,db:Session=Depends(get_db),get_current_user: int = Depends(oauth.get_current_user)): #create a post and return the created post as response to api call
    #post_dict=post.model_dump()
    #post_dict['id']=randrange(0,1000000)
    #my_posts.append(post_dict)
    #return{"data":my_posts}
    print(get_current_user)

#sqlmethod in copy 
#now orm method
    new_post=models.Post(title=post.title,content=post.content,published=post.published,owner_id=get_current_user.id)#create new post
    db.add(new_post)#add new post to db
    db.commit()
    db.refresh(new_post)#refresh new post to get id
    return new_post



@router.get("/getpost/{id}",response_model=schema.PostOut) #find a specific post
def get_post(id:int , db:Session=Depends(get_db),get_current_user: int = Depends(oauth.get_current_user)):
    #post=find_post(int(id))
    #post=db.query(models.Post).filter(models.Post.id==id).first()
    post=db.query(models.Post,func.count(models.Vote.post_id).label("votes")).join(models.Vote,models.Vote.post_id==models.Post.id,isouter=True).group_by(models.Post.id).filter(models.Post.id==id).first()

    if not post:
        raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"post with id:{id} was not found")

    return post

@router.delete("/deletepost/{id}") # delete a post
def delete_post(id:int, db:Session=Depends(get_db),get_current_user: int = Depends(oauth.get_current_user)):
    #index=find_index_post(id)
    post_query=db.query(models.Post).filter(models.Post.id==id)
    post=post_query.first()
    if not post:
    #if index==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id {id} doesn't exist")
    if post.owner_id != get_current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=f"Not authorized to perform requested action")
    post_query.delete(synchronize_session=False)
    db.delete(post)
    db.commit()
    #my_posts.pop(index)
    #return{"msg":"delete"}
    return Response(status_code=status.HTTP_204_NO_CONTENT)

#ORM METHOD TO UPDATE A POST
@router.put("/updatepost/{id}",response_model=schema.PostResponse)#update a post
def update_post(id:int,updated_post:schema.PostCreate,db:Session=Depends(get_db),get_current_user: int = Depends(oauth.get_current_user)):
    post_query=db.query(models.Post).filter(models.Post.id==id)
    post_to_update=post_query.first()
    if not post_to_update:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id {id} doesn't exist")
    if post_to_update.owner_id != get_current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=f"Not authorized to perform requested action")
    post_query.update(updated_post.model_dump(),synchronize_session=False)
    db.commit()
    return post_query.first()