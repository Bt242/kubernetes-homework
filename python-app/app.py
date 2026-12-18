import os
import socket
import time
import math
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

APP_VERSION = os.environ.get("APP_VERSION", "2.0")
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
        "message": "Hello from Python v2.0! (Updated)",
        "application": "Kubernetes homework",
        "version": APP_VERSION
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

def send_single_request(url, seconds, request_id):
    try:
        resp = requests.get(url, params={"seconds": seconds}, timeout=30)
        logging.info(f"[Req #{request_id}] Status: {resp.status_code} | Response: {resp.text[:100]}")
    except requests.exceptions.RequestException as e:
        logging.error(f"[Req #{request_id}] Connection error: {e}")

def run_load_generator():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s"
    )
    target_url = os.getenv("BACKEND_URL", "http://python-backend:8004").rstrip("/")
    endpoint = "/api/compute"
    compute_seconds = float(os.getenv("COMPUTE_DURATION", "5"))
    request_interval = float(os.getenv("REQUEST_INTERVAL", "1"))
    concurrency = int(os.getenv("CONCURRENT_REQUESTS", "3"))
    full_url = f"{target_url}{endpoint}"
    logging.info(
        f"Starting load generator -> URL: {full_url}, seconds={compute_seconds}, "
        f"concurrency={concurrency}, interval={request_interval}s"
    )

    batch = 1
    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        while True:
            logging.info(f"--- Batch #{batch} starting ({concurrency} concurrent requests) ---")
            futures = [
                executor.submit(send_single_request, full_url, compute_seconds, f"{batch}-{i+1}")
                for i in range(concurrency)
            ]
            for future in as_completed(futures):
                future.result()

            batch += 1
            time.sleep(request_interval)

if __name__ == "__main__":
    app_mode = os.getenv("APP_MODE", "server")
    if app_mode == "load-generator":
        run_load_generator()
    else:
        app.run(host="0.0.0.0", port=5000)