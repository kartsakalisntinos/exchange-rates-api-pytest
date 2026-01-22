from pydantic import BaseModel, Field
from typing import Dict, Optional


class HistoricalRatesSuccess(BaseModel):
    result: str
    documentation: Optional[str] = None
    terms_of_use: Optional[str] = None

    year: int
    month: int
    day: int

    base_code: str = Field(..., min_length=3, max_length=3)
    conversion_rates: Dict[str, float]
