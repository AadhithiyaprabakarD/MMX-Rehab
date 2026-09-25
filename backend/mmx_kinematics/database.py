"""
MMX SQLite Database

Stores completed rehabilitation sessions.

The database layer is intentionally independent of:
- MediaPipe
- joint kinematics
- exercise analysis
- frontend code
"""

import sqlite3
from pathlib import Path


class Database:

    def __init__(self, database_path):
        """
        Parameters
        ----------
        database_path : str or Path
            SQLite database location.

            Use ":memory:" for tests.
        """

        self.database_path = str(
            database_path
        )

        self.connection = None

    # ========================================================
    # CONNECT
    # ========================================================

    def _connect(self):
        """
        Open the SQLite connection if necessary.
        """

        if self.connection is None:

            if self.database_path != ":memory:":

                path = Path(
                    self.database_path
                )

                path.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

            self.connection = sqlite3.connect(
                self.database_path
            )

            self.connection.row_factory = (
                sqlite3.Row
            )

        return self.connection

    # ========================================================
    # INITIALIZE
    # ========================================================

    def initialize(self):
        """
        Create the sessions table if it does not exist.
        """

        connection = self._connect()

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                exercise TEXT NOT NULL,

                joint TEXT NOT NULL,

                start_time TEXT,

                end_time TEXT,

                duration_seconds REAL NOT NULL DEFAULT 0.0,

                repetitions INTEGER NOT NULL DEFAULT 0,

                rom REAL NOT NULL DEFAULT 0.0,

                target_reached INTEGER NOT NULL DEFAULT 0,

                feedback TEXT

            )
            """
        )

        connection.commit()

    # ========================================================
    # SAVE SESSION
    # ========================================================

    def save_session(
        self,
        session
    ):
        """
        Save one completed session.

        Returns
        -------
        int
            Newly created session ID.
        """

        connection = self._connect()

        cursor = connection.execute(
            """
            INSERT INTO sessions (

                exercise,
                joint,
                start_time,
                end_time,
                duration_seconds,
                repetitions,
                rom,
                target_reached,
                feedback

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session["exercise"],
                session["joint"],
                session.get("start_time"),
                session.get("end_time"),
                float(
                    session.get(
                        "duration_seconds",
                        0.0
                    )
                ),
                int(
                    session.get(
                        "repetitions",
                        0
                    )
                ),
                float(
                    session.get(
                        "rom",
                        0.0
                    )
                ),
                int(
                    bool(
                        session.get(
                            "target_reached",
                            False
                        )
                    )
                ),
                session.get("feedback")
            )
        )

        connection.commit()

        return cursor.lastrowid

    # ========================================================
    # GET ONE SESSION
    # ========================================================

    def get_session(
        self,
        session_id
    ):
        """
        Retrieve one session by ID.
        """

        connection = self._connect()

        cursor = connection.execute(
            """
            SELECT
                id,
                exercise,
                joint,
                start_time,
                end_time,
                duration_seconds,
                repetitions,
                rom,
                target_reached,
                feedback

            FROM sessions

            WHERE id = ?
            """,
            (
                int(session_id),
            )
        )

        row = cursor.fetchone()

        if row is None:
            return None

        return self._row_to_dict(
            row
        )

    # ========================================================
    # GET ALL SESSIONS
    # ========================================================

    def get_sessions(self):
        """
        Retrieve all stored sessions.

        Returns newest sessions first.
        """

        connection = self._connect()

        cursor = connection.execute(
            """
            SELECT
                id,
                exercise,
                joint,
                start_time,
                end_time,
                duration_seconds,
                repetitions,
                rom,
                target_reached,
                feedback

            FROM sessions

            ORDER BY id DESC
            """
        )

        rows = cursor.fetchall()

        return [
            self._row_to_dict(row)
            for row in rows
        ]

    # ========================================================
    # DELETE SESSION
    # ========================================================

    def delete_session(
        self,
        session_id
    ):
        """
        Delete a session.

        Returns
        -------
        bool
            True if a session was deleted.
        """

        connection = self._connect()

        cursor = connection.execute(
            """
            DELETE FROM sessions
            WHERE id = ?
            """,
            (
                int(session_id),
            )
        )

        connection.commit()

        return (
            cursor.rowcount > 0
        )

    # ========================================================
    # ROW CONVERSION
    # ========================================================

    @staticmethod
    def _row_to_dict(
        row
    ):
        """
        Convert SQLite row into a normal Python dictionary.
        """

        result = dict(row)

        result["target_reached"] = bool(
            result["target_reached"]
        )

        return result

    # ========================================================
    # CLOSE
    # ========================================================

    def close(self):
        """
        Close the database connection.
        """

        if self.connection is not None:

            self.connection.close()

            self.connection = None