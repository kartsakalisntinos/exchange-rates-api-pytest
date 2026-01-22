from config.settings import settings
from src.http.session import get
from src.utils.response_parser import extract_status_and_json


def convert_pair(base: str, target: str, amount: float = 1.0):
    url = f"{settings.BASE_URL}/{settings.API_KEY}/pair/{base}/{target}/{amount}"
    response = get(url)
    return extract_status_and_json(response)
