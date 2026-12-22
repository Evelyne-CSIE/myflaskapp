# myflaskapp

Sample project for the **Deployment Lab: Flask + PostgreSQL** slides
(NTUT Web App Design, 2026). It is the hotel booking page from Web Adv. 2:
Flask reads the `"BookOrder"` table with psycopg2. The database address comes
from the `DATABASE_URL` environment variable, so the same code runs on your
computer, on Render with a Neon database, and on your own Ubuntu server.

```
myflaskapp/
├── app.py
├── requirements.txt
├── templates/index.html
├── static/styles.css
├── .env.example      # copy to .env; never commit .env
├── .gitignore
├── Dockerfile        # Lab B
└── .dockerignore
```

## Step 1: Run it on your computer

You need the `hotel` database from Web Adv. 2 (`auravilla.sql` restored in pgAdmin).

```bash
python -m venv .venv               # or: conda create -n myflaskapp python=3.13
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
```

Put your PostgreSQL password into `DATABASE_URL` in `.env`, then start the app:

```bash
flask --app app run                # → http://localhost:5000
gunicorn app:app                   # macOS / Linux / WSL → http://localhost:8000
```

Gunicorn does not run on Windows. That is fine: Render runs it on Linux for you.
If your password contains `@`, `:` or `/`, percent-encode it in the URL (`@` → `%40`).

## Step 2: Create the database on Neon

1. Sign up at [neon.com](https://neon.com) with GitHub or Google. The Free plan needs no credit card.
2. Create a project. Region: **AWS Asia Pacific (Singapore)**. Keep the default Postgres version.
3. Click **Connect**, turn off **Connection pooling**, and copy the connection string:

   ```
   postgresql://neondb_owner:<password>@ep-xxx.ap-southeast-1.aws.neon.tech/neondb?sslmode=require
   ```

4. In pgAdmin, **Register → Server** and fill in the parts of that string:

   | Field | Value |
   |---|---|
   | Host name | `ep-xxx.ap-southeast-1.aws.neon.tech` |
   | Port | 5432 |
   | Maintenance database | `neondb` |
   | Username | `neondb_owner` |
   | Password | the password from the string |
   | SSL mode (Parameters tab) | require |

The connection string contains the password. Keep it in `.env` and in Render's
Environment, never in Git.

## Step 3: Move the hotel data to Neon

In pgAdmin:

1. Right-click your local `hotel` database → **Backup…** Format **Plain**, file name `hotel.sql`.
   On the **Data Options** tab, under **Do not save**, turn on **Owner** and **Privileges**.
2. Right-click `neondb` under the Neon server → **Restore…** Format **Plain**, choose `hotel.sql`.
3. Open the Query Tool on `neondb` and run `SELECT * FROM "BookOrder";`

Or from a terminal:

```bash
pg_dump --no-owner --no-privileges -d hotel -f hotel.sql
psql -d "<Neon connection string>" -f hotel.sql
```

On Neon your tables belong to `neondb_owner`; the `postgres` role from your
computer does not exist there. Restoring `auravilla.sql` directly also loads the
data, but prints one error for every `OWNER TO postgres` line.
Use the same steps for your final project's database.

Neon Free plan: 1 GB per project and 100 compute hours a month. The database
sleeps after 5 minutes without queries and wakes on the next one, so the first
page after a break takes a moment longer.

## Lab A: Deploy on Render

1. Push this project to your own GitHub repository.
2. Sign in at [render.com](https://render.com) with GitHub.
3. Click **New → Web Service** and pick your repository.
4. Enter these settings:

   | Setting | Value |
   |---|---|
   | Language | Python 3 |
   | Branch | main |
   | Region | Singapore (same region as Neon) |
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `gunicorn app:app` |
   | Instance Type | Free |

5. Under **Environment**, add `DATABASE_URL` (the Neon connection string) and
   `SECRET_KEY`. Generate a `SECRET_KEY` value with:

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

6. Click **Deploy**. When the deploy shows **Live**, open `https://<name>.onrender.com`.

Render sets the `PORT` variable and Gunicorn binds to `0.0.0.0:$PORT` by itself,
so the start command needs no port. Every `git push` to `main` deploys again.

A free instance sleeps after 15 minutes without traffic; the next visit waits
about a minute while it starts.

## Lab B: Deploy with Docker

Test the image first (needs Docker Desktop or Docker in WSL/Linux):

```bash
docker build -t myflaskapp .
docker run -p 8000:8000 --env-file .env myflaskapp      # → http://localhost:8000
```

Inside the container, `localhost` is the container itself. Use the Neon
connection string in `.env`, or `host.docker.internal` instead of `localhost`
to reach the PostgreSQL on your computer.

On Render, create another **New → Web Service** from the same repository, choose
Language **Docker** and Instance Type **Free**, and add the same two environment
variables. Render builds the image from the `Dockerfile` and runs its `CMD`,
which listens on Render's `PORT`.

## Part 2: PostgreSQL on your own Ubuntu server

Install PostgreSQL next to Nginx and Gunicorn, then load the backup from Step 3:

```bash
sudo apt install postgresql
sudo -u postgres createuser --pwprompt hotel
sudo -u postgres createdb -O hotel hotel
psql -d "postgresql://hotel:<password>@localhost/hotel" -f hotel.sql
```

Create `.env` next to `app.py` on the server with
`DATABASE_URL=postgresql://hotel:<password>@localhost/hotel`, then run
`chmod 600 .env`. Gunicorn under systemd reads it through `load_dotenv()`.

- PostgreSQL listens on `localhost` only. Keep it that way and keep port 5432 closed in the firewall.
- To manage it from pgAdmin on your computer, use the **SSH Tunnel** tab instead of opening the port.
- Back up regularly with `pg_dump -d hotel -f backup.sql`.
- If the server's PostgreSQL is older than the pgAdmin that made the backup, a few
  `SET` lines such as `transaction_timeout` print errors; the data still loads.

## Other free PostgreSQL choices

| Service | Free plan | Fits this lab? |
|---|---|---|
| Render Postgres | 1 GB; deleted 30 days after creation (14-day grace period); one per account; no backups | Short demos only |
| Supabase | 500 MB; 2 projects; paused after 1 week without activity | Yes, as an alternative to Neon |
| PythonAnywhere | Free accounts cannot connect to outside databases; its own PostgreSQL is a paid add-on | No |

Free plans change often. These were checked in December 2026.
