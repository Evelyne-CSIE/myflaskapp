
import os
import psycopg2
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for

load_dotenv()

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


@app.route("/book", methods=["POST"])
def book():
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()
    f = request.form

    cur.execute('INSERT INTO "BookOrder" (check_in_date, '
                'check_out_date, booker_name, booker_phone, '
                'booked_rooms) VALUES (%s, %s, %s, %s, %s)',
                (f["check_in"], f["check_out"], f["name"],
                 f["phone"], [f["room"]]))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for("index"))

