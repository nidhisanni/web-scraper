# utils/db.py
import os
from pymongo import MongoClient, UpdateOne
from datetime import datetime

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.environ.get("MONGO_DB", "course_scraper_db")
COLLECTION = os.environ.get("MONGO_COLLECTION", "courses")

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION]

def upsert_courses(course_dicts, key_field="link"):
    """
    Upsert a list of course dicts into MongoDB using link as unique key.
    """
    if not course_dicts:
        return {"inserted": 0, "updated": 0}
    ops = []
    for c in course_dicts:
        # ensure scraped_at
        c.setdefault("scraped_at", datetime.utcnow().isoformat())
        # create upsert operation
        filter_doc = {key_field: c.get(key_field)}
        update_doc = {"$set": c}
        ops.append(UpdateOne(filter_doc, update_doc, upsert=True))
    res = collection.bulk_write(ops, ordered=False)
    return {"matched": res.matched_count, "modified": res.modified_count, "upserted": len(res.upserted_ids) if res.upserted_ids else 0}
