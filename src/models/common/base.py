from pydantic import BaseModel
from typing import Optional


class BaseSuccessResponse(BaseModel):
    result: str