import os
from hashids import Hashids
from urllib.parse import urlparse
import datetime
import uuid

import flask
from flask import request, jsonify
from cassandra.cluster import Cluster

# -----------------------------------------------------------
# Configurações
# -----------------------------------------------------------

CASSANDRA_HOST = os.getenv("CASSANDRA_HOST", "db")
CASSANDRA_KEYSPACE = os.getenv("CASSANDRA_KEYSPACE", "url_shortner")
HASH_SALT = os.getenv("HASH_SALT", "secret_key")

app = flask.Flask(__name__)
cluster = Cluster([CASSANDRA_HOST], port=9042)
session = cluster.connect(CASSANDRA_KEYSPACE)

app.config["DEBUG"] = True

hashids = Hashids(
    salt=HASH_SALT,
    alphabet="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890",
)

# -----------------------------------------------------------
# Funções auxiliares
# -----------------------------------------------------------

def convert_to_base62(url_id) -> str:
    return hashids.encode(url_id)

def is_valid_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        return all([parsed.scheme, parsed.netloc])
    except Exception:
        return False

def get_next_id():
    session.execute("UPDATE counters SET value = value + 1 WHERE name = 'url_id'")
    result = session.execute("SELECT value FROM counters WHERE name = 'url_id'")
    return result.one().value

# -----------------------------------------------------------
# Rotas
# -----------------------------------------------------------

@app.route("/api/<shortcode>", methods=["GET"])
def index(shortcode):
    shortcode_lookup_stmt = session.prepare(
        """
        SELECT * FROM url_shortner.urls 
        WHERE shortcode=? 
        LIMIT 1
        ALLOW FILTERING
        """
    )

    result = session.execute(shortcode_lookup_stmt, [shortcode])
    row = result.one()

    if not row:
        return jsonify({ "message": "url not found" }), 404
    
    response = {
        "long_url": row.long_url
    }
    
    return jsonify(response), 200

@app.route("/api/shorten", methods=["POST"])
def shorten():
    body = request.get_json()

    long_url = body.get("long_url")

    if not long_url:
        return jsonify({ "message": "'long_url' is missing from request body" }), 400

    if not is_valid_url(long_url):
        return jsonify({ "message": "Invalid URL format" }), 400

    next_id = get_next_id()
    shortcode = convert_to_base62(next_id)
    created_at = datetime.datetime.now()

    session.execute(
        """
        INSERT INTO urls (id, shortcode, long_url, created_at)
        VALUES (%s, %s, %s, %s)
        """,
        (uuid.uuid4(), shortcode, long_url, created_at),
    )

    response = {
        "shortcode": shortcode,
        "long_url": long_url,
        "created_at": created_at.isoformat()
    }

    return jsonify(response), 301

# -----------------------------------------------------------
# Inicialização
# -----------------------------------------------------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True, port=8000)