import uvicorn
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import engine, get_db, Base
from models import User, Role
from response_models import UserCreate, UserResponse, UserUpdate

# Создание таблиц в БД
Base.metadata.create_all(bind=engine)

# Инициализация приложения — НАЗВАНИЕ КАК НА СКРИНШОТЕ
app = FastAPI(
    title="kawarag1",
    version="1.0.0",
    description="pracAPI"
)


# ==========================================
# GET /users/select/{user_id} — Get Users
# ==========================================
@app.get("/users/select/{user_id}", response_model=UserResponse, tags=["default"])
async def get_user(user_id: int, db: Session = Depends(get_db)):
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


# ==========================================
# POST /users/add — Add Users
# ==========================================
@app.post("/users/add", response_model=UserResponse, status_code=201, tags=["default"])
async def add_user(user: UserCreate, db: Session = Depends(get_db)):
    """Add Users"""
    try:
        # Получаем роль по названию
        role = db.query(Role).filter(Role.name == user.role_name).first()
        if role is None:
            raise HTTPException(status_code=404, detail=f"Роль '{user.role_name}' не найдена")

        # Проверяем уникальность email
        existing = db.query(User).filter(User.email == user.email).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email уже используется")

        db_user = User(
            name=user.name,
            email=user.email,
            is_active=user.is_active,
            role_id=role.id
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ==========================================
# DELETE /users/delete/{user_id} — Delete Users
# ==========================================
@app.delete("/users/delete/{user_id}", tags=["default"])
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    """Delete Users"""
    try:
        db_user = db.query(User).filter(User.id == user_id).first()
        if db_user is None:
            raise HTTPException(status_code=404, detail="Пользователь не найден")

        db.delete(db_user)
        db.commit()
        return {"message": f"Пользователь '{db_user.name}' удалён", "deleted_user_id": user_id}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ==========================================
# PUT /users/update/{user_id} — Update Users
# ==========================================
@app.put("/users/update/{user_id}", response_model=UserResponse, tags=["default"])
async def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    """Update Users"""
    try:
        db_user = db.query(User).filter(User.id == user_id).first()
        if db_user is None:
            raise HTTPException(status_code=404, detail="Пользователь не найден")

        update_data = user_update.model_dump(exclude_unset=True)

        # Если меняется роль
        if "role_name" in update_data:
            role = db.query(Role).filter(Role.name == update_data["role_name"]).first()
            if role is None:
                raise HTTPException(status_code=404, detail=f"Роль '{update_data['role_name']}' не найдена")
            db_user.role_id = role.id
            del update_data["role_name"]

        # Обновляем остальные поля
        for key, value in update_data.items():
            setattr(db_user, key, value)

        db.commit()
        db.refresh(db_user)
        return db_user
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ==========================================
# ЗАПУСК
# ==========================================
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
