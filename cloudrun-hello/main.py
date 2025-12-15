import os
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.get("/")
def root():
    return {"service": "cloudrun-hello", "message": "ok"}

@app.get("/healthz")
def healthz():
    return "ok", 200

@app.post("/echo")
def echo():
    payload = request.get_json(silent=True) or {}
    return jsonify(received=payload)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    app.run(host="0.0.0.0", port=port)
