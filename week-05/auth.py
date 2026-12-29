"""Authentication helpers for the Week 5 Flask task API."""
from functools import wraps

from flask import current_app, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash


def hash_users(passwords):
    """Return a username-to-password-hash mapping from configured passwords."""
    return {username: generate_password_hash(password) for username, password in passwords.items()}


def protected(handler):
    """Require valid HTTP Basic credentials and pass the username to a route."""
    @wraps(handler)
    def wrapped(*args, **kwargs):
        auth = request.authorization
        user_hashes = current_app.config["USER_HASHES"]
        if (not auth or auth.type.lower() != "basic" or auth.username not in user_hashes
                or not check_password_hash(user_hashes[auth.username], auth.password or "")):
            return jsonify(error="authentication_required", message="valid Basic credentials required"), 401, {
                "WWW-Authenticate": 'Basic realm="tasks"'
            }
        return handler(auth.username, *args, **kwargs)

    return wrapped
