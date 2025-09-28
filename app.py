from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)  # enable CORS for all routes

RASA_URL = "http://localhost:5005/webhooks/rest/webhook"



@app.route("/")
def home():
    return "✅ Flask server is running! Use POST /chat to talk to the bot."


@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        if not data or "message" not in data:
            return jsonify({"error": "No message provided"}), 400

        user_message = data.get("message")

        # send message to Rasa server
        response = requests.post(
            RASA_URL, json={"sender": "user", "message": user_message}
        )

        if response.status_code != 200:
            return jsonify({"error": "Failed to connect to Rasa server"}), 500

        rasa_response = response.json()

        # Extract text messages from Rasa response
        messages = [msg.get("text") for msg in rasa_response if "text" in msg]

        return jsonify({"responses": messages})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(port=8000, debug=True)
