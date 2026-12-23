from pydantic import BaseModel
from typing import Optional


class RoleBase(BaseModel):
    name: str


class RoleCreate(RoleBase):
    pass


class RoleResponse(RoleBase):
    id: int

    class Config:
        from_attributes = True


class UserBase(BaseModel):
    name: str
    email: Optional[str] = None
    is_active: bool = True


class UserCreate(UserBase):
    role_name: str
    password: str



class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    is_active: Optional[bool] = None
    role_name: Optional[str] = None


class UserResponse(UserBase):
    id: int
    role: RoleResponse

    class Config:
        from_attributes = True

class UserCreateAuth(BaseModel):
    name: str
    password: str
    role_name: str

class UserLogin(BaseModel):
    name: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"