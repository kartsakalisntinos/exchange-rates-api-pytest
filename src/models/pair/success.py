from pydantic import BaseModel, Field
from typing import Optional


class PairConversionSuccess(BaseModel):
    result: str
    documentation: Optional[str] = None
    terms_of_use: Optional[str] = None

    time_last_update_unix: int
    time_next_update_unix: int

    base_code: str = Field(..., min_length=3, max_length=3)
    target_code: str = Field(..., min_length=3, max_length=3)

    conversion_rate: float
    conversion_result: float
