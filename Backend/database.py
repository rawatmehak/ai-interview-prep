import os

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.errors import CollectionInvalid, PyMongoError
from pymongo.database import Database

load_dotenv()

_client: MongoClient | None = None
database: Database | None = None
interviews_collection: Collection | None = None


def connect_to_mongodb() -> Collection:
    """Connect to Atlas, verify the connection, and create the interviews collection."""
    global _client, database, interviews_collection

    mongodb_url = os.getenv("MONGODB_URL", "").strip()
    if not mongodb_url:
        raise RuntimeError(
            "MONGODB_URL is missing. Add your MongoDB Atlas connection string to Backend/.env."
        )

    database_name = os.getenv("DATABASE_NAME", "interview_prep").strip()
    if not database_name:
        database_name = "interview_prep"

    if _client is not None and interviews_collection is not None:
        try:
            _client.admin.command("ping")
            return interviews_collection
        except PyMongoError:
            close_mongodb_connection()

    new_client: MongoClient | None = None
    new_database: Database | None = None
    new_collection: Collection | None = None
    try:
        new_client = MongoClient(mongodb_url, serverSelectionTimeoutMS=5000)
        new_client.admin.command("ping")
        new_database = new_client[database_name]
        try:
            new_database.create_collection("interviews")
        except CollectionInvalid:
            pass
        new_collection = new_database["interviews"]
    except (PyMongoError, ValueError) as exc:
        if new_client is not None:
            new_client.close()
        raise ConnectionError(
            "Could not connect to MongoDB Atlas. Check MONGODB_URL and Atlas network access."
        ) from exc

    if new_client is None or new_database is None or new_collection is None:
        raise RuntimeError("MongoDB connection setup did not initialize all handles.")

    _client = new_client
    database = new_database
    interviews_collection = new_collection
    return interviews_collection


def get_interviews_collection() -> Collection:
    """Return the connected interviews collection, connecting when needed."""
    if interviews_collection is None:
        return connect_to_mongodb()
    return interviews_collection


def close_mongodb_connection() -> None:
    """Close the MongoDB client and clear cached database handles."""
    global _client, database, interviews_collection

    if _client is not None:
        _client.close()
    _client = None
    database = None
    interviews_collection = None
