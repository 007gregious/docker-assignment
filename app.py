import os
import time
import random
from flask import Flask, request, render_template_string
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = os.getenv("POSTGRES_DB", "love_db")
DB_USER = os.getenv("POSTGRES_USER", "love_user")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "change_me")
DB_PORT = os.getenv("DB_PORT", "5432")

HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Love Calculator</title>
  <style>
    body { font-family: Arial, sans-serif; background:#f4f6fb; margin:0; padding:35px 15px; color:#20243a; }
    main { max-width:650px; margin:auto; background:white; padding:30px; border-radius:16px; box-shadow:0 8px 30px #18234a18; }
    h1 { color:#d6336c; margin-top:0; } form { display:grid; gap:12px; }
    input, button { padding:13px; border:1px solid #ccd2df; border-radius:8px; font-size:16px; }
    button { background:#d6336c; color:white; border:0; cursor:pointer; font-weight:bold; }
    .result { margin:20px 0; padding:16px; background:#fff0f5; border-radius:10px; }
    li { padding:7px 0; border-bottom:1px solid #eee; }
    .muted { color:#687086; font-size:13px; }
  </style>
</head>
<body><main>
  <h1>❤️ Love Calculator</h1>
  <p>Enter two names to calculate a playful compatibility score.</p>
  <form method="POST">
    <input name="name1" placeholder="First person's name" required maxlength="80">
    <input name="name2" placeholder="Second person's name" required maxlength="80">
    <button type="submit">Calculate compatibility</button>
  </form>
  {% if result is not none %}
    <div class="result"><strong>{{ name1 }} + {{ name2 }}: {{ result }}%</strong><br>{{ message }}</div>
  {% endif %}
  {% if error %}<p style="color:#b00020">{{ error }}</p>{% endif %}
  <h2>Recent calculations</h2>
  {% if history %}
    <ul>{% for item in history %}
      <li>{{ item.name1 }} + {{ item.name2 }} — <strong>{{ item.score }}%</strong></li>
    {% endfor %}</ul>
  {% else %}<p class="muted">No calculations saved yet.</p>{% endif %}
  <p class="muted">Demo application. Results are random and for entertainment only.</p>
</main></body></html>
"""

def connect():
    return psycopg2.connect(
        host=DB_HOST, dbname=DB_NAME, user=DB_USER,
        password=DB_PASSWORD, port=DB_PORT, connect_timeout=3
    )

def initialize_database():
    for attempt in range(30):
        try:
            with connect() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        CREATE TABLE IF NOT EXISTS calculations (
                            id SERIAL PRIMARY KEY,
                            name1 VARCHAR(80) NOT NULL,
                            name2 VARCHAR(80) NOT NULL,
                            score INTEGER NOT NULL,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        )
                    """)
            return
        except psycopg2.OperationalError:
            if attempt == 29:
                raise
            time.sleep(2)

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    name1 = name2 = ""
    error = None
    if request.method == "POST":
        name1 = request.form.get("name1", "").strip()
        name2 = request.form.get("name2", "").strip()
        if not name1 or not name2:
            error = "Please enter both names."
        else:
            result = random.randint(1, 100)
            try:
                with connect() as conn:
                    with conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO calculations (name1, name2, score) VALUES (%s, %s, %s)",
                            (name1, name2, result)
                        )
            except psycopg2.Error:
                error = "The database is temporarily unavailable. Please try again."
                result = None

    history = []
    try:
        with connect() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT name1, name2, score FROM calculations ORDER BY id DESC LIMIT 10")
                history = cur.fetchall()
    except psycopg2.Error:
        error = error or "Could not retrieve calculation history."

    message = "A perfect match!" if result and result >= 80 else (
        "There may be a connection!" if result and result >= 50 else "Keep building your connection!"
    )
    return render_template_string(HTML, result=result, name1=name1, name2=name2,
                                  message=message, history=history, error=error)

if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
