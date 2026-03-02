import os

# Local dev defaults — override with env vars in production
BASE_URL = os.environ.get("APP_URL", "http://127.0.0.1:5000")
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
