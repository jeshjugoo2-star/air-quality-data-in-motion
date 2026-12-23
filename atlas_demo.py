import os
from getpass import getpass
from urllib.parse import quote_plus
import uvicorn

password = quote_plus(getpass("Enter Atlas password: "))
os.environ["MONGO_URI"] = (
    f"mongodb+srv://airquality_motion_user:{password}"
    "@airqualitycluster.lc9mjen.mongodb.net/?authSource=admin"
)

uvicorn.run("analysis_service:app", host="127.0.0.1", port=8012)