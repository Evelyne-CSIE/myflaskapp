# myflaskapp

Sample project for the **Deployment Lab: Flask + PostgreSQL** slides
(NTUT Web App Design, 2026). It is the hotel booking page from Web Adv. 2:
Flask reads the `"BookOrder"` table with psycopg2. The database address comes
from the `DATABASE_URL` environment variable, so the same code runs on your
computer, on Render with a Render Postgres database, and on your own Ubuntu server.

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

## Step 2: Create the database on Render

1. Sign in at [render.com](https://render.com) with GitHub. The Free plan needs no credit card.
2. Click **New → Postgres** and enter these settings:

   | Setting | Value |
   |---|---|
   | Name, Database, User | `hotel` |
   | Region | Singapore |
   | Instance Type | Free |

   If you leave Database and User empty, Render picks the names, and you cannot change them later.

3. Click **Create Database** and wait until it is ready. Then click **Connect**
   (top right). Every Render database has two URLs:

   | URL | Host looks like | Use it for |
   |---|---|---|
   | Internal Database URL | `dpg-xxxx-a` | The app on Render, in the same region only |
   | External Database URL | `dpg-xxxx-a.singapore-postgres.render.com` | pgAdmin and your computer |

   ```
   postgresql://hotel:<password>@dpg-xxxx-a.singapore-postgres.render.com/hotel
   ```

Both URLs contain the password. Keep them in `.env` and in Render's
Environment, never in Git.

Render Free Postgres: 1 GB, one free database per workspace, no backups. It
expires 30 days after creation, and Render deletes it with its data 14 days
later unless you upgrade. Keep `hotel.sql` from Step 4: when the database
expires, delete it, create a new one, restore `hotel.sql` and update
`DATABASE_URL`.

## Step 3: Connect pgAdmin to Render

Right-click **Servers → Register → Server…** and fill in the parts of the
External Database URL:

| Tab | Field | Value |
|---|---|---|
| General | Name | `Render` |
| Connection | Host name/address | `dpg-xxxx-a.singapore-postgres.render.com` |
| Connection | Port | 5432 |
| Connection | Maintenance database | `hotel` |
| Connection | Username | `hotel` |
| Connection | Password | the part between `hotel:` and `@`; turn on **Save password** |
| Parameters | SSL mode | require |

Render rejects unencrypted connections from outside. By default it accepts any
IP address with the right password; you can restrict this under **Networking**
on the database's Info page.

If it doesn't connect:

- `No SNI information found`: you typed an IP address. Use the full host name.
- Host not found: you copied the Internal URL. Use the External one.
- It keeps timing out: the network may block port 5432. Try a phone hotspot.

## Step 4: Move the hotel data to Render

In pgAdmin:

1. Right-click your local `hotel` database → **Backup…** Format **Plain**, file name `hotel.sql`.
   On the **Data Options** tab, under **Do not save**, turn on **Owner** and **Privileges**.
2. Right-click `hotel` under the Render server → **Restore…** Format **Plain**, choose `hotel.sql`.
3. Open the Query Tool on it and run `SELECT * FROM "BookOrder";`

Or from a terminal:

```bash
pg_dump --no-owner --no-privileges -d hotel -f hotel.sql
psql -d "<External Database URL>" -f hotel.sql
```

On Render your tables belong to the `hotel` user that Render created; the
`postgres` role from your computer does not exist there.

No `hotel` database on your computer? Download
[auravilla.sql](https://drive.google.com/file/d/1-rNJoNmuUhwLxzlqS2ODzlS_tD_zIZOJ/view?usp=drive_link)
(plain SQL) and restore it on Render directly. The data loads, with one
harmless error for every `OWNER TO postgres` line.
Use the same steps for your final project's database.

## Lab A: Deploy on Render

1. Push this project to your own GitHub repository.
2. In the Render dashboard, click **New → Web Service** and pick your repository.
3. Enter these settings:

   | Setting | Value |
   |---|---|
   | Language | Python 3 |
   | Branch | main |
   | Region | Singapore (same region as the database) |
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `gunicorn app:app` |
   | Instance Type | Free |

4. Under **Environment**, add `DATABASE_URL` (the database's **Internal
   Database URL**) and `SECRET_KEY`. Generate a `SECRET_KEY` value with:

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

5. Click **Deploy**. When the deploy shows **Live**, open `https://<name>.onrender.com`.

Render sets the `PORT` variable and Gunicorn binds to `0.0.0.0:$PORT` by itself,
so the start command needs no port. Every `git push` to `main` deploys again.
The Internal URL only works when the app and the database are in the same region.

A free instance sleeps after 15 minutes without traffic; the next visit waits
about a minute while it starts.

## Lab B: Deploy with Docker

Test the image first (needs Docker Desktop or Docker in WSL/Linux):

```bash
docker build -t myflaskapp .
docker run -p 8000:8000 --env-file .env myflaskapp      # → http://localhost:8000
```

Inside the container, `localhost` is the container itself. Put Render's
External Database URL in `.env`, or use `host.docker.internal` instead of
`localhost` to reach the PostgreSQL on your computer.

On Render, create another **New → Web Service** from the same repository, choose
Language **Docker** and Instance Type **Free**, and add the same two environment
variables. Render builds the image from the `Dockerfile` and runs its `CMD`,
which listens on Render's `PORT`.

## Part 2: PostgreSQL on your own Ubuntu server

Install PostgreSQL next to Nginx and Gunicorn, then load the backup from Step 4:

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

[Neon](https://neon.com) suits a database that must last longer than a month,
such as your final project's: the database never expires. Create a project in
the Singapore region, click **Connect**, turn off **Connection pooling** (or
delete `-pooler` from the host), and put the string in `DATABASE_URL`; the code
stays the same. In pgAdmin, use the user `neondb_owner` and the database
`neondb`. A Neon database sleeps after 5 minutes without queries and wakes on
the next one.

| Service | Free plan | Fits this lab? |
|---|---|---|
| Neon | 1 GB per project; 100 compute hours a month; never expires | Yes, especially for the final project |
| Supabase | 500 MB; 2 projects; paused after 1 week without activity | Yes, as another alternative |
| PythonAnywhere | Free accounts cannot connect to outside databases; its own PostgreSQL is a paid add-on | No |

Free plans change often. These were checked in December 2026.
