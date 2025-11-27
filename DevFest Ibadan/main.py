import os
import json
import datetime
from flask import Flask, request, jsonify
from google.cloud import pubsub_v1

app = Flask(__name__)

# CONFIGURATION
# We use a fallback just in case the env var isn't set, but it usually is.
PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT") 
TOPIC_ID = "your-pub/sub-topic-id" #remember to change this

publisher = pubsub_v1.PublisherClient()
# If PROJECT_ID is None (rare), this line might fail, so we ensure it exists or use the hardcoded one if needed.
if not PROJECT_ID:
    # Fallback to the mannually use Project ID if auto-detect fails
    PROJECT_ID = "your-project-id" #remember to change this

topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)

@app.route("/", methods=["POST"])
def receive_score():
    try:
        # 1. Get Data
        raw_data = request.get_json()
        print(f"Received raw data: {raw_data}") 
        
        # 2. Validate
        if not raw_data or 'player_name' not in raw_data:
            return jsonify({"error": "Invalid data"}), 400

        # 3. Clean Data (Force types)
        clean_data = {
            "player_name": str(raw_data.get("player_name")),
            "word": str(raw_data.get("word")),
            "time_taken": float(raw_data.get("time_taken", 0.0)),
            # Use Standard SQL Format: YYYY-MM-DD HH:MM:SS
            "submission_timestamp": datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
        }

        print(f"Publishing: {clean_data}")

        # 4. Publish
        future = publisher.publish(topic_path, json.dumps(clean_data).encode("utf-8"))
        message_id = future.result()

        return jsonify({"status": "success", "message_id": message_id}), 200

    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
