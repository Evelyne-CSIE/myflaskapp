import os
from flask import Flask

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "dev-only")

@app.route("/")
def index():
    return "Hello, NTUT 2026!"
