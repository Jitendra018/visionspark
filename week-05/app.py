"""Week 5: an in-memory Flask task API with Basic authentication."""
import os

from flask import Flask, jsonify, render_template

from auth import hash_users
from tasks import tasks_bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        USER_PASSWORDS={
            "student": os.environ.get("DEMO_PASSWORD", "local-demo-only"),
            "reviewer": os.environ.get("DEMO_PASSWORD_REVIEWER", "reviewer-local-only"),
        },
    )
    if test_config:
        app.config.update(test_config)
    app.config["USER_HASHES"] = hash_users(app.config["USER_PASSWORDS"])
    app.extensions["task_store"] = {"items": {}, "next_id": 1}
    app.register_blueprint(tasks_bp)

    @app.get("/")
    def status_page():
        return render_template("status.html")

    @app.get("/health")
    def health():
        return jsonify(status="ok"), 200

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
