import os
import threading
import time

import requests
from bson import ObjectId
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient

from config import MONGO_URI

app = Flask(__name__)
CORS(app)

client = MongoClient(MONGO_URI)
db = client["pirate_todo"]
tasks_collection = db["tasks"]


def calculate_xp():
    completed = list(tasks_collection.find({"completed": True}))
    return sum(task.get("xp", 10) for task in completed)


@app.route("/ping", methods=["GET"])
def ping():
    return jsonify({"status": "alive"})


@app.route("/tasks", methods=["GET"])
def get_tasks():
    tasks = []
    for task in tasks_collection.find().sort("created_at", 1):
        task["_id"] = str(task["_id"])
        tasks.append(task)
    return jsonify({"tasks": tasks, "xp": calculate_xp()})


@app.route("/tasks", methods=["POST"])
def add_task():
    data = request.json
    if not data or not data.get("title", "").strip():
        return jsonify({"error": "Title required"}), 400
    task = {
        "title": data["title"].strip(),
        "completed": False,
        "xp": int(data.get("xp", 10)),
        "created_at": datetime.utcnow(),
    }
    result = tasks_collection.insert_one(task)
    task["_id"] = str(result.inserted_id)
    return jsonify({"message": "Task added", "task": task}), 201


@app.route("/tasks/<task_id>", methods=["PUT"])
def update_task(task_id):
    try:
        data = request.json
        tasks_collection.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": {"completed": bool(data["completed"])}},
        )
        return jsonify({"message": "Updated"})
    except Exception:
        return jsonify({"error": "Invalid task id"}), 400


@app.route("/tasks/<task_id>", methods=["DELETE"])
def delete_task(task_id):
    try:
        tasks_collection.delete_one({"_id": ObjectId(task_id)})
        return jsonify({"message": "Deleted"})
    except Exception:
        return jsonify({"error": "Invalid task id"}), 400


# ── Keep-alive thread ────────────────────────────────────────────────────────
# Pings /ping every 10 minutes so free-tier hosts (Render, Railway, etc.)
# never spin the server down.  Set APP_URL or RENDER_EXTERNAL_URL env var
# to the public URL of the deployed service.
def _keepalive():
    app_url = os.environ.get("APP_URL") or os.environ.get("RENDER_EXTERNAL_URL")
    if not app_url:
        return
    app_url = app_url.rstrip("/")
    time.sleep(60)  # let the server fully boot first
    while True:
        try:
            requests.get(f"{app_url}/ping", timeout=10)
        except Exception:
            pass
        time.sleep(10 * 60)  # ping every 10 minutes


_keepalive_thread = threading.Thread(target=_keepalive, daemon=True)
_keepalive_thread.start()
# ─────────────────────────────────────────────────────────────────────────────


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
