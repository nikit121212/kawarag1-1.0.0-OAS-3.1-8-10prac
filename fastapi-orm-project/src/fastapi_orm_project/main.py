import uvicorn
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from .database import engine, get_db, Base
from .models import User, Role
from .response_models import UserCreate, UserResponse, UserUpdate
from .security import create_access_token, hash_password, verify_password
from .dependencies import get_current_user, require_role
from fastapi.security import OAuth2PasswordRequestForm

# Создание таблиц в БД
Base.metadata.create_all(bind=engine)

# Инициализация приложения
app = FastAPI(
    title="kawarag1",
    version="1.0.0",
    description="pracAPI"
)

# Роуты авторизации
@app.post("/auth/register", response_model=UserResponse, status_code=201, tags=["auth"])
async def register(data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.name == data.name).first():
        raise HTTPException(400, "Логин занят")
    role = db.query(Role).filter(Role.name == data.role_name).first()
    if role is None:
        raise HTTPException(404, f"Роль '{data.role_name}' не найдена")
    user = User(
        name=data.name,
        hashed_password=hash_password(data.password),
        role_id=role.id
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@app.post("/auth/login", tags=["auth"])
async def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.name == form.username).first()
    if not user or not user.hashed_password or not verify_password(form.password, user.hashed_password):
        raise HTTPException(401, "Неверный логин или пароль", headers={"WWW-Authenticate": "Bearer"})
    return {"access_token": create_access_token(user.id, user.role.name), "token_type": "bearer"}

# Защищённый роут
@app.get("/users/select/{user_id}", response_model=UserResponse, tags=["default"])
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get Users"""
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(status_code=404, detail="Пользователь не найден")
        return user
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
