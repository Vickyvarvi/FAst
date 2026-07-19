


from app.models import User
from sqlalchemy.orm import Session
from app.schemas import UserCreate, UserUpdate
from fastapi import HTTPException, status
from pydantic import EmailStr
from app.security import hash_password,






def add_user(user: UserCreate,db: Session):
    existing_user = get_user_by_email_id(user.email,db)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"User already exists")
    
    hashed_password = hash_password(user.password)

    new_user = User(
        username=user.username,
        email=user.email,
        password=hashed_password,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def get_user_by_id(user_id:int,db:Session,):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id {user_id} not found")
    return db_user

def get_user_by_email_id(email:EmailStr,db:Session,):
    db_user = db.query(User).filter(User.email == email).first()
    return db_user



def get_user_full_list(db:Session):
    db_users = db.query(User).all()
    return db_users

# def update_user(user_id:int, user:UserUpdate, db:Session):
#     db_user =db.query(User).filter(User.id == user_id).first()
#     if db_user:
#         db_user.username = user.username
#         db_user.email = user.email
#         db_user.password = user.password
#         db.commit()
#         db.refresh(db_user)
#         return db_user
#     raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id {user_id} not found")

def delete_user(user_id:int, db:Session):
    db_user = db.query(User).filter(User.id == user_id).first()
    if db_user:
        db.delete(db_user)
        db.commit()
        return f"User with id {user_id} has been deleted successfully"
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id {user_id} not found")


def updated_user(user_id:int,user:UserUpdate, db:Session):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id {user_id} not found")
    if user.username is not None:
        db_user.username = user.username
    if user.email is not None:
        db_user.email = user.email
    if user.password is not None:
        db_user.password = user.password
    db.commit()
    db.refresh(db_user)
    db.close()
    return db_user 









