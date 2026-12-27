"""SQLite storage layer.

Where is the data stored?
-------------------------
In a single file:  data/hospital.db   (inside the project folder)

SQLite is a file-based database built into Python (sqlite3 module), so no
database server or extra installation is needed. Two tables are used:

- patients : one row per patient, including vitals, severity, category,
             status (waiting / treated) and admission order.
- history  : one row per history entry, linked by patient_id.

Because the data lives in a file, patients are still there when the
program is closed and opened again. Copying the .db file is a full backup.
"""

from __future__ import annotations

import os
import sqlite3

DEFAULT_DB_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "data", "hospital.db"
)


class Storage:
    def __init__(self, db_path: str = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        self._conn = sqlite3.connect(db_path)
        self._conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS patients (
                patient_id     TEXT PRIMARY KEY,
                name           TEXT NOT NULL,
                age            INTEGER NOT NULL,
                complaint      TEXT NOT NULL,
                heart_rate     INTEGER NOT NULL,
                oxygen_level   INTEGER NOT NULL,
                pain_level     INTEGER NOT NULL,
                conscious      INTEGER NOT NULL,
                severity_score INTEGER NOT NULL,
                category       TEXT NOT NULL,
                arrival_time   TEXT NOT NULL,
                status         TEXT NOT NULL DEFAULT 'waiting',
                admission_order INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS history (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT NOT NULL,
                entry      TEXT NOT NULL
            );
            """
        )
        self._conn.commit()

    # ------------------------------------------------------------------
    def save_patient(self, patient, admission_order: int) -> None:
        self._conn.execute(
            """
            INSERT OR REPLACE INTO patients VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                patient.patient_id, patient.name, patient.age,
                patient.complaint, patient.heart_rate, patient.oxygen_level,
                patient.pain_level, int(patient.conscious),
                patient.severity_score, patient.category,
                patient.arrival_time, "waiting", admission_order,
            ),
        )
        self._conn.execute(
            "DELETE FROM history WHERE patient_id = ?", (patient.patient_id,)
        )
        self._conn.executemany(
            "INSERT INTO history (patient_id, entry) VALUES (?, ?)",
            [(patient.patient_id, entry) for entry in patient.history],
        )
        self._conn.commit()

    def update_status(self, patient, status: str) -> None:
        self._conn.execute(
            "UPDATE patients SET status = ? WHERE patient_id = ?",
            (status, patient.patient_id),
        )
        self._conn.execute(
            "DELETE FROM history WHERE patient_id = ?", (patient.patient_id,)
        )
        self._conn.executemany(
            "INSERT INTO history (patient_id, entry) VALUES (?, ?)",
            [(patient.patient_id, entry) for entry in patient.history],
        )
        self._conn.commit()

    def delete_patient(self, patient_id: str) -> None:
        self._conn.execute(
            "DELETE FROM patients WHERE patient_id = ?", (patient_id,)
        )
        self._conn.execute(
            "DELETE FROM history WHERE patient_id = ?", (patient_id,)
        )
        self._conn.commit()

    # ------------------------------------------------------------------
    def load_all(self) -> list[dict]:
        """All patients in admission order, each with its history entries."""
        rows = self._conn.execute(
            "SELECT * FROM patients ORDER BY admission_order"
        ).fetchall()
        patients = []
        for row in rows:
            record = dict(row)
            record["history"] = [
                r["entry"]
                for r in self._conn.execute(
                    "SELECT entry FROM history WHERE patient_id = ? ORDER BY id",
                    (record["patient_id"],),
                )
            ]
            patients.append(record)
        return patients

    def is_empty(self) -> bool:
        row = self._conn.execute("SELECT COUNT(*) AS c FROM patients").fetchone()
        return row["c"] == 0

    def close(self) -> None:
        self._conn.close()
