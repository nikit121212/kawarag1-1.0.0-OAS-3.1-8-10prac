from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import jwt
from .config import SECRET_KEY, ALGORITHM  # ← добавлена точка
from .database import get_db
from .models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=401,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    try:
        payload = jwt.decode(
            token, SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"require": ["exp", "sub"]},
        )
    except jwt.ExpiredSignatureError:
        raise unauthorized("Срок токена истёк")
    except jwt.InvalidTokenError:
        raise unauthorized("Неверный токен")

    user = db.get(User, int(payload["sub"]))
    if user is None or not user.is_active:
        raise unauthorized("Пользователь не найден")
    return user

def require_role(*roles: str):
    def checker(user: User = Depends(get_current_user)):
        if user.role.name not in roles:
            raise HTTPException(403, "Недостаточно прав")
        return user
    return checker