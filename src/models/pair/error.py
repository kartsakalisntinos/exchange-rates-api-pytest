from pydantic import BaseModel


class ErrorResponse(BaseModel):
    result: str
    error_type: str
