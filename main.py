from fastapi import FastAPI,Depends

import models
from database import engine
from routers import post,user,auth,votes
#models.Base.metadata.create_all(bind=engine) #create models/tables in db
  

#create dependecy to connect db and close connectionm when done
app = FastAPI()
print("test")
my_posts=[{"title":"hi","content":"hello","id":5},{"title":"gg","content":"bb","id":6}]
@app.get("/")
async def root():
    return {"message": "Hello World"}
#@app.get("/sqlalchemy")
#def test_posts(db:Session=Depends(get_db)):
    #posts=db.query(models.Post).all() # performs sql query   #its a test route to check if sqlalchemy is working or not
    #return{"data":posts}

app.include_router(post.router) #include post router
app.include_router(user.router) #include user router
app.include_router(auth.router) #include auth router
app.include_router(votes.router)#include vote router



