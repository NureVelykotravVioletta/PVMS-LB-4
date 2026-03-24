from pymongo import MongoClient
from datetime import datetime

MONGO_URI = "mongodb+srv://violettavelykotrav:cjPRnLNwXqOIJtZn@cluster0.f3s89ay.mongodb.net/"

client = MongoClient(MONGO_URI)
db = client["schedule_bot"]
users_collection = db["users"]


def add_user(user_id: int, name: str | None, username: str | None) -> None:
    existing_user = users_collection.find_one({"user_id": user_id})

    if not existing_user:
        users_collection.insert_one({
            "user_id": user_id,
            "name": name,
            "username": username,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })


def get_users_count() -> int:
    return users_collection.count_documents({})