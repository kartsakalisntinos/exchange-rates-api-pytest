from config.settings import settings
from src.http.session import get
from src.utils.response_parser import extract_status_and_json


def get_historical_rates(base: str, year: int, month: int, day: int):
    url = (
        f"{settings.BASE_URL}/{settings.API_KEY}"
        f"/history/{base}/{year}/{month}/{day}"
    )
    response = get(url)
    return extract_status_and_json(response)
