from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime

class LoginRequest(BaseModel):
    ...

class TokenResponse(BaseModel):
    ...