import os


class Settings:
    BASE_URL = "https://v6.exchangerate-api.com/v6"
    API_KEY = os.getenv("EXCHANGE_RATE_API_KEY", "<FILL IN HERE>")


settings = Settings()
