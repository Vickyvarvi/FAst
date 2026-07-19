from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.schemas import UserCreate,UserResponse,UserUpdate,TokenResponse,UserLogin
from app.service import add_user,get_user_by_id,get_user_full_list,delete_user, updated_user
from app.database import get_db
from app.security import get_current_user,login_user
from app.models import User

router = APIRouter()

@router.get("/users/profile",response_model = UserResponse)
def get_profile(current_user:User = Depends(get_current_user)):
        return current_user

@router.post("/users",response_model = UserResponse )
def create_user(user:UserCreate, db:Session = Depends(get_db)):
        return add_user(user,db)

@router.get("/users/{user_id}",response_model = UserResponse)
def get_user(user_id:int,db:Session = Depends(get_db)):
        return get_user_by_id(user_id,db)

@router.get("/users",response_model = list[UserResponse])
def get_all_users(db:Session = Depends(get_db)):
        return get_user_full_list(db)

@router.put("/users/{user_id}",response_model = UserResponse)
def update_user_info(user_id:int,user:UserUpdate,db:Session = Depends(get_db)):
        return updated_user(user_id,user,db)

@router.delete("/users/{user_id}")
def delete_users(user_id:int,db:Session = Depends(get_db)):
        return delete_user(user_id,db)


@router.patch("/users/{user_id}",response_model = UserResponse)
def update_user_info(user_id:int,user:UserUpdate,db:Session = Depends(get_db)):
        return updated_user(user_id,user,db)

@router.post("/users/login")
def User_login(user:UserLogin,db:Session = Depends(get_db)):
        return login_user(user,db)

