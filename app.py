import os
import json
import urllib.request
import urllib.error
from flask import Flask, request, Response

app = Flask(__name__)

# Read the API token from an environment variable (set this in Render's dashboard)
API_TOKEN = os.environ.get("FOOTBALL_DATA_TOKEN", "")


@app.route("/")
def home():
    return {"status": "ok", "message": "World Cup proxy is running"}


@app.route("/<path:path>")
def proxy(path):
    if not API_TOKEN:
        return Response(
            json.dumps({"error": "FOOTBALL_DATA_TOKEN environment variable is not set"}),
            status=500,
            mimetype="application/json",
        )

    url = f"https://api.football-data.org/{path}"
    if request.query_string:
        url += f"?{request.query_string.decode()}"

    req = urllib.request.Request(url, headers={"X-Auth-Token": API_TOKEN})

    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            body = res.read()
            status = res.status
    except urllib.error.HTTPError as e:
        body = e.read()
        status = e.code
    except Exception as e:
        body = json.dumps({"error": str(e)}).encode()
        status = 502

    response = Response(body, status=status, mimetype="application/json")
    response.headers["Access-Control-Allow-Origin"] = "*"
    return response


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8787))
    app.run(host="0.0.0.0", port=port)
