from pydantic import BaseModel, SecretStr


class Login(BaseModel):
    email: str
    password: SecretStr


class LoginResponse(BaseModel):
    msg: str
    token: str
