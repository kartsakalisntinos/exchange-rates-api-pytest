import json
import requests
from src.logger import get_logger

logger = get_logger(__name__)


def get(url: str):
    logger.info(f"HTTP GET {url}")

    response = requests.get(url)

    logger.info(f"Status code: {response.status_code}")

    try:
        response_json = response.json()
        logger.debug(
            "Response body:\n%s",
            json.dumps(response_json, indent=2)[:2000]  # prevent spam
        )
    except ValueError:
        logger.warning("Response body is not valid JSON")

    return response
