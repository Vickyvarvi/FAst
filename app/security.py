from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from datetime import datetime,timedelta,timezone
from app.configuration import ALGORITHM,SECRET_KEY,REFRESH_TOKEN_EXPIRE_DAYS,ACCESS_TOKEN_EXPIRE_MINUTES
from jose import jwt
from app.database import get_db
from fastapi import HTTPException, status
from app.service import get_user_by_id

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(first_time_password: str):
    return pwd_context.hash(first_time_password)

def verify_password(input_password:str, hashed_password:str):
    return pwd_context.verify(input_password, hashed_password)

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/users/login"
)

def login_user(user:UserLogin, db:Session):
    db_user = get_user_by_email_id(user.email,db) 
    
    if not db_user: raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"Incorrect login credentials")
    
    if not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"Incorrect login credentials")
    return {"message": "Login successful"}

def create_access_token(data:dict):
    payload_to_encode = data.copy()

    expire_time = datetime.now(timezone.utc) + timedelta(minutes = ACCESS_TOKEN_EXPIRE_MINUTES)

    payload_to_encode.update({"exp":expire_time,"type":"access"})

    encoded_jwt = jwt.encode(to_encode,SECRET_KEY,algorithm = ALGORITHM)

    return encoded_jwt

def create_refresh_token(data:dict):
    payload_to_encode = data.copy()

    expire_time = datetime.now(timezone.utc) + timedelta(days = REFRESH_TOKEN_EXPIRE_DAYS)

    payload_to_encode.update({"exp":expire_time,"type":"refresh"})

    encoded_jwt = jwt.encode(to_encode,SECRET_KEY,algorithm = ALGORITHM)

    return encoded_jwt

def get_current_user(token:str = Depends(oauth2_scheme),db:Session = Depends(get_db)):
    try:
        payload = jwt.decode(token,SECRET_KEY,algorithms = [ALGORITHM])
    

        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials")

    except JWTError:
    
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials")

    user = get_user_by_id(int(user_id), db)

    if  user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials")
    return user

