import os

from dotenv import load_dotenv


load_dotenv()


APP_ENV = os.getenv(
    "APP_ENV",
    "development"
).strip().lower()


DEBUG = os.getenv(
    "DEBUG",
    "false"
).strip().lower() == "true"


ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]


if APP_ENV not in {"development", "production"}:
    raise RuntimeError(
        "APP_ENV must be development or production."
    )


if APP_ENV == "production" and DEBUG:
    raise RuntimeError(
        "Debug mode must be disabled in production."
    )
if APP_ENV == "production":
    if not ALLOWED_ORIGINS:
        raise RuntimeError(
            "ALLOWED_ORIGINS must be configured in production."
        )

    if any(
        "localhost" in origin or "127.0.0.1" in origin
        for origin in ALLOWED_ORIGINS
    ):
        raise RuntimeError(
            "Localhost origins are not allowed in production."
        )