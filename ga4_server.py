from flask import Flask, jsonify
from ga4_report import generate_report

app = Flask(__name__)

@app.route("/stats", methods=["GET"])
def stats():
    try:
        return jsonify({"status": "ok", "report": generate_report()})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "GA4 Report Server is running!"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
