from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class HistoricalRatesErrorResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    result: str
    error_type: str = Field(..., alias="error-type")

    documentation: Optional[str] = None
    terms_of_use: Optional[str] = Field(None, alias="terms-of-use")
