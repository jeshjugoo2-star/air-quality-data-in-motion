import os
from fastapi import FastAPI, Query, HTTPException
from pymongo import MongoClient
from pymongo.errors import PyMongoError

app = FastAPI(title="Air Quality Streaming API")

client = MongoClient(
    os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/"),
    serverSelectionTimeoutMS=3000,
    tz_aware=True,
)
readings = client["air_quality_stream_db"]["stream_readings"]

@app.get("/")
def root():
    return {"message": "Air Quality Streaming API"}

@app.get("/health")
def health():
    try:
        client.admin.command("ping")
        return {"status": "healthy"}
    except PyMongoError:
        raise HTTPException(503, "Database unavailable")

@app.get("/count")
def count(run_id: str):
    return {
        "run_id": run_id,
        "total_records": readings.count_documents({"run_id": run_id})
    }

@app.get("/readings")
def get_readings(run_id: str, limit: int = Query(10, ge=1, le=100)):
    return list(readings.find(
        {"run_id": run_id}, {"_id": 0}
    ).sort("sequence", 1).limit(limit))