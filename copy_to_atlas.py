from getpass import getpass
from pymongo import MongoClient

host = "airqualitycluster.lc9mjen.mongodb.net"
run_id = "2d3d3580da11"
db_name = "air_quality_stream_db"

password = getpass("Enter your Assignment 2 Atlas password: ")

with MongoClient("mongodb://127.0.0.1:27019/",
                 serverSelectionTimeoutMS=5000) as source:
    with MongoClient(f"mongodb+srv://{host}/",
                     username="airquality_motion_user",
                     password=password,
                     authSource="admin",
                     serverSelectionTimeoutMS=15000) as atlas:

        atlas.admin.command("ping")
        print("MongoDB Atlas connection: SUCCESS")

        batches = {}
        for name, expected in [
            ("stream_readings", 100),
            ("pig_co_results", 23),
        ]:
            docs = list(source[db_name][name].find({"run_id": run_id}))
            if len(docs) != expected:
                raise SystemExit(f"Unexpected source count: {name}")
            batches[name] = docs

        for name, docs in batches.items():
            collection = atlas[db_name][name]
            for doc in docs:
                collection.replace_one(
                    {"_id": doc["_id"]}, doc, upsert=True
                )

            print(name, ":", collection.count_documents(
                {"run_id": run_id}
            ))