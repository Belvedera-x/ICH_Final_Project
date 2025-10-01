from log_writer import get_mongo_collection


def top_n_queries():
    """Возвращает топ-5 поисковых запросов по частоте (ключевое слово или genre+params). """
    coll = get_mongo_collection()
    pipeline = [
        {
            "$group": {
                "_id": {
                    "type": "$type",
                    "keyword": "$params.keyword",
                    "genre": "$params.genre",
                    "year_from": "$params.year_from",
                    "year_to": "$params.year_to"
                },
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"count": -1}},
        {"$limit": 5}
    ]
    return list(coll.aggregate(pipeline))


def last_n_searches():
    """Возвращает последние 5 поисков, сортируя по timestamp desc."""
    coll = get_mongo_collection()
    cursor = coll.find().sort("timestamp", -1).limit(5)
    return list(cursor)