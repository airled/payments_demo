from pydantic import BaseModel, EmailStr, ConfigDict

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserAccountsQueryParams(BaseModel):
    offset: int = 0
    limit: int = 100

class UserPaymentsQueryParams(BaseModel):
    offset: int = 0
    limit: int = 100

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str

class UserCreateParams(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserUpdateParams(BaseModel):
    email: EmailStr | None = None
    password: str | None = None
    name: str | None = None
