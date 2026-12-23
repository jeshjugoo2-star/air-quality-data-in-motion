import re
import time
from datetime import datetime, timezone
from uuid import uuid4

import pandas as pd
from pymongo import MongoClient

readings = pd.read_csv("stream_readings.csv", nrows=100)
run_id = uuid4().hex[:12]

with MongoClient("mongodb://127.0.0.1:27017/",
                 serverSelectionTimeoutMS=3000) as client:
    client.admin.command("ping")
    collection = client["air_quality_stream_db"]["stream_readings"]
    print(f"Replay run: {run_id}", flush=True)

    for seq, row in enumerate(readings.to_dict("records"), start=1):
        event_time = row.pop("timestamp")
        row.pop("Date")
        row.pop("Time")
        measurements = {
            re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_"):
                None if pd.isna(value) else value
            for name, value in row.items()
        }

        collection.insert_one({
            "run_id": run_id,
            "sequence": seq,
            "event_time": event_time,
            "event_hour": datetime.fromisoformat(event_time).hour,
            "received_at_utc": datetime.now(timezone.utc),
            **measurements,
        })
        print(f"{seq:03}/{len(readings):03} inserted | {event_time}", flush=True)
        if seq < len(readings):
            time.sleep(1)

    print("MongoDB count for this run:",
          collection.count_documents({"run_id": run_id}))
    