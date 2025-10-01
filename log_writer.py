from datetime import datetime
from pymongo import MongoClient
import config


def get_mongo_collection():
    client = MongoClient(config.MONGO_URI)
    db = client[config.MONGO_DB]
    coll_name = f"final_project_{config.GROUP}_{config.FULL_NAME}".lower()
    return db[coll_name]

"""логи запросов в MongoDB."""

def log_search(search_type: str, params: dict, result_count: int):
    try:
        coll = get_mongo_collection()
        doc = {
            "timestamp": datetime.utcnow(),
            "type": search_type,
            "params": params,
            "result_count": result_count,
        }
        coll.insert_one(doc)
    except Exception as e:
        print("Ошибка записи в MongoDB:", e)
