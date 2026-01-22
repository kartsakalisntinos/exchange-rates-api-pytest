from pydantic import Field
from typing import Dict
from src.models.common.base import BaseSuccessResponse


class LatestRatesSuccess(BaseSuccessResponse):
    time_last_update_unix: int
    time_next_update_unix: int
    base_code: str = Field(..., min_length=3, max_length=3)
    conversion_rates: Dict[str, float]
