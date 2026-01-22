from typing import Any, Dict, Optional, Tuple
import requests
from src.logger import get_logger

logger = get_logger(__name__)


def extract_status_and_json(
    response: requests.Response,
) -> Tuple[int, Optional[Dict[str, Any]]]:
    status_code = response.status_code

    try:
        payload = response.json()
        return status_code, payload
    except ValueError:
        return status_code, None
