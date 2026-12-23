import os
from math import isclose
from fastapi import FastAPI, HTTPException
from pymongo import MongoClient
from pymongo.errors import PyMongoError

app = FastAPI(title="Air Quality Analysis Service")

client = MongoClient(
    os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/"),
    serverSelectionTimeoutMS=3000,
)
db = client["air_quality_stream_db"]

@app.get("/")
def root():
    return {"message": "Air Quality Analysis Service"}

@app.get("/health")
def health():
    try:
        client.admin.command("ping")
        return {"status": "healthy"}
    except PyMongoError:
        raise HTTPException(503, "Database unavailable")

@app.get("/co")
def co_by_hour(run_id: str):
    return list(db.stream_readings.aggregate([
        {"$match": {"run_id": run_id,
                    "co_gt": {"$type": "number", "$ne": -200}}},
        {"$group": {"_id": "$event_hour",
                    "valid_count": {"$sum": 1},
                    "mean_co": {"$avg": "$co_gt"}}},
        {"$sort": {"_id": 1}},
        {"$project": {"_id": 0, "event_hour": "$_id",
                      "valid_count": 1, "mean_co": 1}}
    ]))

@app.get("/comparison")
def comparison(run_id: str):
    mongo = {r["event_hour"]: r for r in co_by_hour(run_id)}
    pig = {
        r["event_hour"]: r for r in
        db.pig_co_results.find({"run_id": run_id}, {"_id": 0})
    }

    full_match = bool(mongo) and set(mongo) == set(pig) and all(
        mongo[h]["valid_count"] == pig[h]["valid_count"]
        and isclose(mongo[h]["mean_co"], pig[h]["mean_co"],
                    abs_tol=1e-6, rel_tol=0)
        for h in mongo
    )

    return {
        "run_id": run_id,
        "mongo_groups": len(mongo),
        "pig_groups": len(pig),
        "valid_co_readings": sum(r["valid_count"] for r in mongo.values()),
        "comparison": "PASS" if full_match else "FAIL"
    }