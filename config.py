
from pydantic_settings import BaseSettings
class Settings(BaseSettings): #environment variables to store sensitive data like db username,password,secret key etc to make our app run
    database_hostname:str
    database_port:str
    database_password:str
    database_name:str
    database_username:str
    secret_key:str
    algorithm:str
    access_token_expire_minutes:int
    class Config():
        env_file=".env"
        
settings=Settings() #create settings object to access environment variables  