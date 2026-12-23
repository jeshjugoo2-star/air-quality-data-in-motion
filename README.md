# Air Quality Data in Motion
**Student:** Anushka Lochun | **Cohort:** BDA 7

## Project overview
This project simulates a stream of historical air quality readings and compares MongoDB aggregation with Apache Pig batch processing.

## Dataset
UCI Air Quality: https://archive.ics.uci.edu/dataset/360/air%2Bquality
The cleaned dataset contains 9,357 records. The demonstration replays 100 readings in timestamp order.

## Local implementation
Activate the Python virtual environment and install dependencies.

```powershell
python -m pip install -r requirements.txt
python prepare_stream.py
python replay_stream.py
```

The replay creates a new run ID. Use that ID in the export, import, copy and endpoint tests if reproducing the experiment with a new run.

1. Run `export_pig_input.py` to export valid CO readings from MongoDB.
2. Run `co_by_hour.pig` using Apache Pig 0.18.0, Hadoop 2.10.2 and Java 8 in Docker local mode.
3. Run `import_pig_results.py` to compare and store Pig's results back into MongoDB.
4. Start the API and analysis services using Uvicorn on ports 8010 and 8011.

## Docker Compose
```powershell
docker compose up -d --build
python copy_run.py
```
Gateway: http://127.0.0.1:8085/

## Kubernetes
Use the Docker Desktop Kubernetes context.
```powershell
kubectl apply -f k8s/mongodb.yaml
kubectl apply -f k8s/services.yaml
```
Forward MongoDB to port 27020 and run `copy_to_kubernetes.py` in another terminal.
Forward Nginx to port 8086 for gateway verification.

## Online database
MongoDB Atlas hosts the separate air_quality_stream_db database. Use copy_to_atlas.py and atlas_demo.py with authorized credentials entered privately when prompted. No password is stored in the source code.

## Observed results
- Test run: 2d3d3580da11
- Streamed readings: 100
- Valid CO readings: 95
- Matching hourly groups: 23
- Pig versus MongoDB comparison: PASS
- PASS also verified through Docker Compose, Kubernetes and the Atlas-backed analysis service.

## Limitations
The stream is a replay of historical observations, not a live sensor feed. The local APIs are not publicly hosted. Only the MongoDB Atlas database is hosted online.