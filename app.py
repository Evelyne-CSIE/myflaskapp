import os
import psycopg2
from dotenv import load_dotenv
from flask import Flask, render_template

load_dotenv()  # reads .env on your computer; Render sets its own variables

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "dev-only")
DATABASE_URL = os.environ["DATABASE_URL"]

@app.route("/")
def index():
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()
    cur.execute('SELECT check_in_date, check_out_date, '
                'booker_name FROM "BookOrder"')
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("index.html", data=data)
