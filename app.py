from flask import Flask, request, Response
from datetime import datetime, timezone
import os
import sys
import time

app = Flask(__name__)

# === Configuration ===
SECRET_PATH = os.environ.get("SECRET_PATH")
if not SECRET_PATH:
    print("ERROR: SECRET_PATH environment variable not set.", file=sys.stderr)
    sys.exit(1)

RATE_LIMIT_SECONDS = 1.0  # each IP can hit once every 1 second
last_hits = {}  # { ip: last_request_time }

# === Helper to get client IP ===
def get_client_ip(req):
    xff = req.headers.get("X-Forwarded-For", "")
    if xff:
        return xff.split(",")[0].strip()
    return req.remote_addr

# === Endpoint ===
@app.route(SECRET_PATH, methods=["GET"])
def get_ip():
    ip = get_client_ip(request)
    now = time.time()

    # --- Rate limiting ---
    last_time = last_hits.get(ip, 0)
    if now - last_time < RATE_LIMIT_SECONDS:
        # Completely silent for rate-limited hits
        return Response(status=204)  # 204 No Content

    # Update last hit time only if not rate-limited
    last_hits[ip] = now

    # Log only valid requests
    ts = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    print(f"[{ts}] Hit from {ip}")

    # Return just the IP address as plain text
    return Response(ip, mimetype="text/plain")  # no newline

# === Run Flask directly ===
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, threaded=True)
