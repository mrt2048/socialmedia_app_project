from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import psycopg2
import time
from psycopg2.extras import RealDictCursor
from config import settings
from urllib.parse import quote_plus
#format of connection string we have to pass into sqlalchemy to connect to db
password = quote_plus(settings.database_password)
sqlalchemy_database_url= (f"postgresql://{settings.database_username}:{password}@"f"{settings.database_hostname}:{settings.database_port}/"f"{settings.database_name}")
#engine is for sqlalchemy to connect to db
print(settings.database_password)
print(sqlalchemy_database_url)
engine=create_engine(sqlalchemy_database_url)
# session = talk to db and commit changes
SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base = declarative_base() #all models will inherit from this class

def get_db():
    db = SessionLocal() #create session with db
    try:
        yield db
    finally:
        db.close()



#try: #connection try
    #conn=psycopg2.connect(host='Localhost',database='fastapidb',user='postgres',password='iNTERNSHIPDEDO@2004',cursor_factory=RealDictCursor)
    #cursor=conn.cursor() #executesqlcommands
    #print("database success") 
#except Exception as error:
    #print("failed")
    #print(error) 