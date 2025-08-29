from datetime import datetime, timedelta
import sqlite3
from pathlib import Path
import csv

DB_PATH = Path("data/attendance.db")

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS attendance ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "name TEXT NOT NULL,"
        "ts TEXT NOT NULL,"
        "source TEXT"
        ");"
    )
    conn.commit()
    return conn

def write_event(conn, name: str, source: str):
    ts = datetime.now().isoformat(timespec="seconds")
    cur = conn.cursor()
    cur.execute("INSERT INTO attendance (name, ts, source) VALUES (?, ?, ?);", (name, ts, source))
    conn.commit()
    day = datetime.now().strftime("%Y-%m-%d")
    csv_path = Path(f"attendance_{day}.csv")
    new = not csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["name", "timestamp", "source"])
        w.writerow([name, ts, source])

class Cooldown:
    """Avoid duplicate marks in a short time window per person."""
    def __init__(self, seconds: int = 300):
        self.seconds = seconds
        self.last_seen = {}

    def ok(self, name: str) -> bool:
        now = datetime.now()
        last = self.last_seen.get(name)
        if not last or (now - last) > timedelta(seconds=self.seconds):
            self.last_seen[name] = now
            return True
        return False
