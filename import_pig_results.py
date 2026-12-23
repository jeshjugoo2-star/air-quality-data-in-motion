from pathlib import Path
from math import isclose
from pymongo import MongoClient

run_id = "2d3d3580da11"
pig = {}

for file in Path("pig_job/pig_co_results").glob("part-*"):
    for line in file.read_text(encoding="utf-8").splitlines():
        hour, count, avg = line.split("\t")
        hour = int(hour)
        if hour in pig:
            raise SystemExit("Duplicate hour in Pig output.")
        pig[hour] = (int(count), float(avg))

with MongoClient("mongodb://127.0.0.1:27017/",
                 serverSelectionTimeoutMS=3000) as client:
    db = client["air_quality_stream_db"]

    mongo = {
        r["_id"]: (r["count"], r["mean_co"])
        for r in db.stream_readings.aggregate([
            {"$match": {"run_id": run_id,
                        "co_gt": {"$type": "number", "$ne": -200}}},
            {"$group": {"_id": "$event_hour",
                        "count": {"$sum": 1},
                        "mean_co": {"$avg": "$co_gt"}}}
        ])
    }

    if not pig or set(pig) != set(mongo):
        raise SystemExit("Hourly results do not match.")

    for hour, (count, avg) in pig.items():
        mc, ma = mongo[hour]
        if count != mc or not isclose(avg, ma, abs_tol=1e-6, rel_tol=0):
            raise SystemExit(f"Mismatch at hour {hour}")

    for hour, (count, avg) in sorted(pig.items()):
        db.pig_co_results.update_one(
            {"_id": f"{run_id}:{hour}"},
            {"$set": {
                "run_id": run_id,
                "event_hour": hour,
                "valid_count": count,
                "mean_co": avg
            }},
            upsert=True
        )

    print("Pig versus MongoDB: PASS")
    print("Matching hourly groups:", len(pig))
    print("Valid CO readings:", sum(c for c, a in pig.values()))
    print("Pig results in MongoDB:",
          db.pig_co_results.count_documents({"run_id": run_id}))