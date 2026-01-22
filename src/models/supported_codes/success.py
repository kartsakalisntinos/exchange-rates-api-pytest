from pydantic import BaseModel
from typing import List


class SupportedCodesSuccess(BaseModel):
    result: str
    supported_codes: List[List[str]]
