
from fastapi.security import OAuth2PasswordBearer
from datetime import datetime,timedelta,timezone
from app.configuration import ALGORITHM,SECRET_KEY,REFRESH_TOKEN_EXPIRE_DAYS,ACCESS_TOKEN_EXPIRE_MINUTES
from jose import jwt,JWTError
from sqlalchemy.orm import Session
from app.database import get_db
from fastapi import Depends, HTTPException, status
from app.service import get_user_by_id,get_user_by_email_id,verify_password
from app.schemas import RefreshTokenRequest
import uuid
from app.models import RevokedToken


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/users/login"
)

def login_user(email: str, password: str, db: Session):

    db_user = get_user_by_email_id(email, db)

    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect login credentials"
        )

    if not verify_password(password, db_user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect login credentials"
        )

    token_data = {
        "sub": str(db_user.id)
    }

    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


def create_access_token(token_data:dict):

    payload_to_encode = token_data.copy()

    expire_time = datetime.now(timezone.utc) + timedelta(minutes = ACCESS_TOKEN_EXPIRE_MINUTES)

   

    payload_to_encode.update({"exp":expire_time,"type":"access"})

    encoded_jwt = jwt.encode(payload_to_encode,SECRET_KEY,algorithm = ALGORITHM)

    return encoded_jwt

def create_refresh_token(token_data:dict):

    payload_to_encode = token_data.copy()

    expire_time = datetime.now(timezone.utc) + timedelta(days = REFRESH_TOKEN_EXPIRE_DAYS)

    jti = str(uuid.uuid4())

    payload_to_encode.update({"exp":expire_time,"type":"refresh","jti":jti})

    encoded_jwt = jwt.encode(payload_to_encode,SECRET_KEY,algorithm = ALGORITHM)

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

def refresh_access_token(token_request:RefreshTokenRequest, db: Session):

    try:

        token = token_request.refresh_token

        payload = jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])

        token_type = payload.get("type")

        if token_type != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials")

            # 1. Get jti from refresh token
        jti = payload.get("jti")

        # 2. Make sure jti exists
        if jti is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )

        # 3. Check revoked_tokens table
        if is_jti_revoked(jti, db):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has been revoked"
            )

            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials")

    except JWTError:
    
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials")

    user_id = payload.get("sub")

    if user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials")

    user = get_user_by_id(int(user_id),db)

    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials")

    token_data = {
        "sub": str(user.id)
    }

    access_token = create_access_token(token_data)

    return {"access_token":access_token,"token_type":"bearer"}


def revoke_token(jti: str, db: Session):

    revoked_token = RevokedToken(jti=jti)

    db.add(revoked_token)
    db.commit()
    db.refresh(revoked_token)

    return revoked_token


def logout_user(token_request: RefreshTokenRequest, db: Session):
        try:

            token = token_request.refresh_token

            payload = jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])

            jti = payload.get("jti")

            if jti is None:
                raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token")
            
            token_type = payload.get("type")

            if  token_type != "refresh":
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials")
            
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
        
        revoke_token(jti,db)
        return {"message": "Logged out successfully"}


def is_jti_revoked(jti,db):
    
    revoked_jti = db.query(RevokedToken).filter(RevokedToken.jti == jti).first()

    return revoked_jti