import os
import psycopg2
from dotenv import load_dotenv
from flask import Flask, render_template

load_dotenv()  # reads .env on your computer; Render sets its own variables

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "dev-only")
# DATABASE_URL = "postgresql://neondb_owner:npg_VBzeQ5xm3KgE@ep-long-wildflower-bilsdv18-pooler.c-5.ap-southeast-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
DATABASE_URL = "postgresql://ntut01_user:Ww6hDXOH1mAPFEwtXi1F7jIAv04OlOAf@dpg-dclbmfgm7kps739v73d0-a.oregon-postgres.render.com/ntut01"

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
