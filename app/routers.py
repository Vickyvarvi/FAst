from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.schemas import UserCreate,UserResponse
from app.service import add_user,get_user_by_id
from app.database import get_db

router = APIRouter()


@router.post("/users",response_model = UserResponse )
def create_user(user:UserCreate, db:Session = Depends(get_db)):
        return add_user(user,db)

@router.get("/users/{user_id}",response_model = UserResponse)
def get_user(user_id:int,db:Session = Depends(get_db)):
        return get_user_by_id(user_id,db)