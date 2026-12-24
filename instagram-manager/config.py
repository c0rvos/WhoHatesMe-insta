import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

DATA_DIR = Path(os.environ.get("WHOHATEME_DATA_DIR") or Path.home() / ".whohateme").expanduser().resolve()
load_dotenv(DATA_DIR / ".env")


class Settings:
    def __init__(self):
        self.app_name: str = os.getenv("APP_NAME", "Instagram Manager")
        self.debug: bool = os.getenv("DEBUG", "False").lower() in ("true", "1", "yes")
        self.secret_key: str = os.getenv("SECRET_KEY", "default_secret_key")

        self.api_port: int = int(os.getenv("API_PORT", "8000"))

        self.jwt_secret_key: str = os.getenv("JWT_SECRET_KEY", "default_jwt_secret")
        self.jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
        self.access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

        self.instagram_rate_limit_delay: int = int(os.getenv("INSTAGRAM_RATE_LIMIT_DELAY", "2"))
        self.max_unfollow_per_hour: int = int(os.getenv("MAX_UNFOLLOW_PER_HOUR", "50"))

        # Profil régional envoyé à Instagram. Il doit correspondre à votre IP
        # pour réduire les blocages « version de l'application obsolète ».
        # Défauts : Maroc (fr_MA, MA, +212, UTC+1). Ajustez via .env si besoin.
        self.instagram_locale: str = os.getenv("INSTAGRAM_LOCALE", "fr_MA")
        self.instagram_country: str = os.getenv("INSTAGRAM_COUNTRY", "MA")
        self.instagram_country_code: int = int(os.getenv("INSTAGRAM_COUNTRY_CODE", "212"))
        self.instagram_timezone_offset: int = int(os.getenv("INSTAGRAM_TIMEZONE_OFFSET", "3600"))


@lru_cache()
def get_settings():
    return Settings()
