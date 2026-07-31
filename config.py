import os

from dotenv import load_dotenv


load_dotenv()


class Config:
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "development-secret-key"
    )

    MONGO_URI = os.getenv("MONGO_URI")

    MONGO_DATABASE = os.getenv(
        "MONGO_DATABASE",
        "shortfilm_contest"
    )

    MAX_CONTENT_LENGTH = 10 * 1024 * 1024

    MAIL_SERVER = os.getenv(
        "MAIL_SERVER",
        "smtp.gmail.com"
    )

    MAIL_PORT = int(
        os.getenv("MAIL_PORT", "587")
    )

    MAIL_USE_TLS = (
        os.getenv("MAIL_USE_TLS", "True").lower()
        == "true"
    )

    MAIL_USE_SSL = (
        os.getenv("MAIL_USE_SSL", "False").lower()
        == "true"
    )

    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")

    MAIL_DEFAULT_SENDER = os.getenv(
        "MAIL_DEFAULT_SENDER",
        MAIL_USERNAME
    )