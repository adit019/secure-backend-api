from pydantic import BaseModel, Field

class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=32)
    password: str = Field(min_length=6, max_length=72)

class LoginIn(RegisterIn):
    pass

class TaskCreateIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)

class TaskPatchIn(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    status: str | None = None
