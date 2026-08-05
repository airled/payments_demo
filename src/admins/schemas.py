from pydantic import BaseModel, ConfigDict, EmailStr

class AdminLogin(BaseModel):
    email: EmailStr
    password: str

class AdminResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str

class AdminUsersQueryParams(BaseModel):
    offset: int = 0
    limit: int = 100
