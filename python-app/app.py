import os
import socket
import time
import math
import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

APP_VERSION = os.environ.get("APP_VERSION", "1.0")
HOSTNAME = socket.gethostname()

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    limit = int(math.isqrt(n)) + 1
    for i in range(3, limit, 2):
        if n % i == 0:
            return False
    return True

@app.route("/api/message", methods=["GET"])
def get_message():
    return jsonify({
        "message": "Hello from Python!",
        "application": "Kubernetes homework"
    })

@app.route("/api/info", methods=["GET"])
def get_info():
    return jsonify({
        "hostname": HOSTNAME,
        "version": APP_VERSION
    })
    
@app.route("/api/compute", methods=["GET"])
def compute():
    raw_seconds = request.args.get("seconds", default="1")
    try:
        duration = float(raw_seconds)
    except ValueError:
        return jsonify({"error": "Invalid 'seconds' parameter"}), 400
    
    duration = max(0.0, min(duration, 15.0))
    
    start_time = time.time()
    count = 0
    num = 2
    
    while (time.time() - start_time) < duration:
        if is_prime(num):
            count += 1
        num += 1
    
    execution_time = round(time.time() - start_time, 2)
    
    return jsonify({
        "hostname": HOSTNAME,
        "execution_time": execution_time,
        "calculation": "prime numbers",
        "result": count
    })
    
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200

def run_load_generator():
    target_url = os.environ.get("TARGET_URL", "http://backend-service:5000/api/compute?seconds=2")
    interval = float(os.environ.get("REQUEST_INTERVAL", "0.5"))
    
    print(f"Load generator elindult -> cél: {target_url}, időköz: {interval}s", flush=True)
    while True:
        try:
            response = requests.get(target_url, timeout=20)
            print(f"[{response.status_code}] {response.text}", flush=True)
        except Exception as e:
            print(f"Hiba a kérés küldésekor: {e}", flush=True)
        time.sleep(interval)
        
if __name__ == "__main__":
    app_mode = os.environ.get("APP_MODE", "server")
    if app_mode == "load-generator":
        run_load_generator()
    else:
        port = int(os.environ.get("PORT", 5000))
        app.run(host="0.0.0.0", port=port)