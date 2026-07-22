from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.schemas import UserCreate,UserResponse,UserUpdate,TokenResponse,RefreshTokenRequest
from app.service import add_user,get_user_by_id,get_user_full_list,delete_user, updated_user
from app.database import get_db
from app.security import get_current_user,login_user,refresh_access_token,logout_user
from app.models import User
from fastapi.security import OAuth2PasswordRequestForm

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

@router.post("/users/login",response_model=TokenResponse)
def User_login(form_data: OAuth2PasswordRequestForm = Depends(),db:Session = Depends(get_db)):
            return login_user(form_data.username,form_data.password,db)

@router.post("/users/refresh")
def get_refresh_token(refresh_token:RefreshTokenRequest,db:Session = Depends(get_db)):
        return refresh_access_token(refresh_token,db)

@router.post("/users/logout")
def user_logout(token_request:RefreshTokenRequest,current_user:User = Depends(get_current_user), db:Session = Depends(get_db)):
        return logout_user(token_request,db)