from config.settings import settings
from src.http.session import get
from src.utils.response_parser import extract_status_and_json


def get_supported_codes():
    url = f"{settings.BASE_URL}/{settings.API_KEY}/codes"
    response = get(url)
    return extract_status_and_json(response)
