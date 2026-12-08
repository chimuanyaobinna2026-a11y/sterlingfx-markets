from pydantic import BaseModel, EmailStr, Field

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class OrderIn(BaseModel):
    symbol: str = Field(min_length=2, max_length=20)
    side: str
    notional: float = Field(gt=0, le=1000000)
