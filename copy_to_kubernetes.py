from pymongo import MongoClient

run_id = "2d3d3580da11"
db_name = "air_quality_stream_db"

with MongoClient("mongodb://127.0.0.1:27019/",
                 serverSelectionTimeoutMS=3000) as source:
    with MongoClient("mongodb://127.0.0.1:27020/",
                     serverSelectionTimeoutMS=3000) as target:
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
            collection = target[db_name][name]
            for doc in docs:
                collection.replace_one({"_id": doc["_id"]}, doc, upsert=True)

            print(name, ":", collection.count_documents({"run_id": run_id}))
