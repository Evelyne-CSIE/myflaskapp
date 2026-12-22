# myflaskapp

Sample project for the **Deployment Lab: Free Hosting** slides
(NTUT Web App Design, 2026). It is the smallest Flask app that deploys
cleanly to Render, Docker or PythonAnywhere, so you can check each step
before deploying your own project.

| Branch | What it adds |
|---|---|
| `main` | The app from "Step 1: Make the App Deployable" |
| `database` | A guestbook page that stores data in SQLite locally and in Neon Postgres when `DATABASE_URL` is set |

```
myflaskapp/
├── app.py
├── requirements.txt
├── templates/
├── static/
├── .gitignore
├── Dockerfile        # Lab B
└── .dockerignore
```

## Run it on your computer

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

gunicorn app:app                   # macOS / Linux / WSL → http://localhost:8000
flask --app app run                # Windows             → http://localhost:5000
```

Gunicorn does not run on Windows. That is fine: Render runs it on Linux for you.

## Lab A: Deploy on Render

1. Push this project to your own GitHub repository.
2. Sign in at [render.com](https://render.com) with GitHub.
3. Click **New → Web Service** and pick your repository.
4. Enter these settings:

   | Setting | Value |
   |---|---|
   | Language | Python 3 |
   | Branch | main |
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `gunicorn app:app` |
   | Instance Type | Free |

5. Under **Environment**, add `SECRET_KEY`. Generate a value with:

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
docker run -p 8000:8000 myflaskapp      # → http://localhost:8000
```

On Render, create another **New → Web Service** from the same repository, choose
Language **Docker** and Instance Type **Free**. Render builds the image from the
`Dockerfile` and runs its `CMD`, which listens on Render's `PORT`.

## Lab C: Deploy on PythonAnywhere

1. Sign up for a free **Beginner** account at [pythonanywhere.com](https://www.pythonanywhere.com).
2. Open a **Bash** console:

   ```bash
   git clone <your-repo-url>
   python3.12 -m venv ~/venv
   source ~/venv/bin/activate
   pip install -r myflaskapp/requirements.txt
   ```

3. Open the **Web** tab → Add a new web app → **Manual configuration** → Python 3.12.
4. Set **Source code** to `/home/<user>/myflaskapp` and **Virtualenv** to `/home/<user>/venv`.
5. Open the WSGI file linked on the Web tab, replace its content with:

   ```python
   import sys
   sys.path.insert(0, "/home/<user>/myflaskapp")
   from app import app as application
   ```

6. Click **Reload** and open `https://<user>.pythonanywhere.com`.

Free web apps expire after one month unless you extend them on the Web tab.

## Database: Neon Postgres

Render's free instances have no persistent disk, so a SQLite file disappears on
every redeploy, restart or sleep. The `database` branch shows the fix:

```bash
git switch database
```

1. Sign up at [neon.com](https://neon.com) and create a project.
2. Copy the connection string (`postgresql://…`).
3. On Render, add it under **Environment** as `DATABASE_URL`.
4. Deploy the `database` branch and open `/guestbook`.

Without `DATABASE_URL` the app uses a local SQLite file (`instance/local.db`),
so it still runs on your computer.

## Common errors

| What you see | Likely cause | Fix |
|---|---|---|
| `No module named 'flask'` or `gunicorn: command not found` in the build log | Package missing from `requirements.txt` | `pip freeze > requirements.txt`, then push again |
| `No open ports detected` | App listens on 127.0.0.1 or a fixed port | Start with `gunicorn app:app` |
| 500 Internal Server Error | Missing environment variable or a code error | Read **Logs**; add the variable under **Environment** |
| `TemplateNotFound` | Folder or file name differs in upper/lower case | Linux paths are case sensitive: use `templates/` |
| Data gone after a redeploy | SQLite file on the free instance's disk | Store data in Neon Postgres |
| First visit takes about a minute | Free instance was asleep | Expected on the free plan |

## What to submit

1. Public URL of your running app (Render or PythonAnywhere)
2. GitHub repository link with `app.py`, `requirements.txt` and `.gitignore`
3. Screenshot of the dashboard with the latest deploy marked **Live**
4. A README section with the platform, build and start commands, and the names
   of your environment variables (never their values)
