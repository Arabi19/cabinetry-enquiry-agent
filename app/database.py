import sqlite3
from contextlib import closing
from pathlib import Path

from app.models import Enquiry

DB_PATH = Path(__file__).resolve().parent.parent / "enquiries.db"


def connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS enquiries (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               submission_id TEXT NOT NULL UNIQUE,
               data TEXT NOT NULL,
               created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
           )"""
    )
    return conn


def save_enquiry(enquiry: Enquiry, submission_id: str, db_path: Path = DB_PATH) -> str:
    """Save once per submission_id and return the reference number."""
    if not enquiry.ready_to_submit():
        raise ValueError(f"Missing fields: {', '.join(enquiry.missing_fields())}")

    with closing(connect(db_path)) as conn:
        with conn:  # commits on success, rolls back on error
            conn.execute(
                "INSERT INTO enquiries (submission_id, data) VALUES (?, ?) "
                "ON CONFLICT(submission_id) DO NOTHING",
                (submission_id, enquiry.model_dump_json()),
            )
        row = conn.execute(
            "SELECT id FROM enquiries WHERE submission_id = ?", (submission_id,)
        ).fetchone()
    return f"ENQ-{row[0]:04d}"


def list_enquiries(db_path: Path = DB_PATH) -> list[dict]:
    """For the local review page only. Never give this to the language model."""
    with closing(connect(db_path)) as conn:
        rows = conn.execute("SELECT id, data, created_at FROM enquiries ORDER BY id").fetchall()
    return [
        {
            "reference": f"ENQ-{row_id:04d}",
            "created_at_utc": created_at,
            **Enquiry.model_validate_json(data).model_dump(mode="json"),
        }
        for row_id, data, created_at in rows
    ]
