import csv
from pymongo import MongoClient

run_id = "2d3d3580da11"
valid_co = {"run_id": run_id, "co_gt": {"$type": "number", "$ne": -200}}

with MongoClient("mongodb://127.0.0.1:27017/",
                 serverSelectionTimeoutMS=3000) as client:
    readings = client["air_quality_stream_db"]["stream_readings"]
    rows = list(readings.find(
        valid_co, {"_id": 0, "event_hour": 1, "co_gt": 1}
    ).sort("sequence", 1))

    if not rows:
        raise SystemExit("No valid CO readings found. Nothing exported.")

    with open("pig_co_input.tsv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerows((row["event_hour"], row["co_gt"]) for row in rows)

    print(f"Exported {len(rows)} valid CO readings to pig_co_input.tsv")
    print("MongoDB results: hour | count | average CO")
    for row in readings.aggregate([
        {"$match": valid_co},
        {"$group": {"_id": "$event_hour", "count": {"$sum": 1},
                    "mean_co": {"$avg": "$co_gt"}}},
        {"$sort": {"_id": 1}},
    ]):
        print(f"{row['_id']:02d} | {row['count']:2d} | {row['mean_co']:.6f}")
        