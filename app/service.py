
from app.models import User
from sqlalchemy.orm import Session
from app.schemas import UserCreate








def add_user(user: UserCreate,db: Session):
    db_user = User(
        username=user.username,
        email=user.email,
        password=user.password,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_id(user_id:int,db:Session,):
    user = db.query(User).filter(User.id == user_id).first()
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
