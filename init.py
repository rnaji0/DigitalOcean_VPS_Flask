from flask import Flask, jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address


app = Flask(__name__)
limiter = Limiter(
    key_func=lambda: request.args.get("token"), 
    app=app
)

@app.errorhandler(429)
def ratelimit_error(e):
    return jsonify(error="ratelimit exceeded", message="You have exceeded the allowed number of requests per second."), 429


from app import routes

