import certifi

from flask_mail import Mail
from pymongo import MongoClient


mail = Mail()

mongo_client = None
mongo_db = None


def init_mongodb(app):
    global mongo_client
    global mongo_db

    mongo_uri = app.config.get("MONGO_URI")

    database_name = app.config.get(
        "MONGO_DATABASE",
        "shortfilm_contest"
    )

    if not mongo_uri:
        raise RuntimeError(
            "MONGO_URI environment variable is missing."
        )

    mongo_client = MongoClient(
        mongo_uri,
        tls=True,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=20000,
        connectTimeoutMS=20000
    )

    mongo_client.admin.command("ping")

    mongo_db = mongo_client[database_name]

    app.logger.info(
        "Connected to MongoDB database: %s",
        database_name
    )