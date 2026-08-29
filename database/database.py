import os
import sqlite3

try:
    import psycopg2
    import psycopg2.extras
except ImportError:
    psycopg2 = None


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DATABASE_DIR = os.path.join(
    BASE_DIR,
    "database"
)

SQLITE_DATABASE_PATH = os.path.join(
    DATABASE_DIR,
    "app.db"
)

DATABASE_URL = os.getenv(
    "DATABASE_URL"
)


# ==========================================
# POSTGRESQL CONNECTION WRAPPER
# ==========================================

class PostgreSQLConnection:

    def __init__(self, connection):
        self.connection = connection

    # ======================================
    # EXECUTE
    # ======================================

    def execute(
        self,
        query,
        parameters=None
    ):

        # Convert SQLite-style placeholders
        # ? -> PostgreSQL-style %s

        query = query.replace(
            "?",
            "%s"
        )

        # IMPORTANT:
        # RealDictCursor makes PostgreSQL rows
        # behave like dictionaries.
        #
        # This allows existing code such as:
        #
        # dict(activity)
        #
        # to work correctly.

        cursor = self.connection.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        )

        if parameters is None:

            cursor.execute(
                query
            )

        else:

            cursor.execute(
                query,
                parameters
            )

        return PostgreSQLCursor(
            cursor
        )

    # ======================================
    # CURSOR
    # ======================================

    def cursor(self):

        return self.connection.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        )

    # ======================================
    # COMMIT
    # ======================================

    def commit(self):

        self.connection.commit()

    # ======================================
    # ROLLBACK
    # ======================================

    def rollback(self):

        self.connection.rollback()

    # ======================================
    # CLOSE
    # ======================================

    def close(self):

        self.connection.close()


# ==========================================
# POSTGRESQL CURSOR WRAPPER
# ==========================================

class PostgreSQLCursor:

    def __init__(
        self,
        cursor
    ):

        self.cursor = cursor

    # ======================================
    # FETCH ONE
    # ======================================

    def fetchone(self):

        return self.cursor.fetchone()

    # ======================================
    # FETCH ALL
    # ======================================

    def fetchall(self):

        return self.cursor.fetchall()

    # ======================================
    # ITERATION
    # ======================================

    def __iter__(self):

        return iter(
            self.cursor.fetchall()
        )

    # ======================================
    # CLOSE
    # ======================================

    def close(self):

        self.cursor.close()

    # ======================================
    # ROW COUNT
    # ======================================

    @property
    def rowcount(self):

        return self.cursor.rowcount

    # ======================================
    # LAST ROW ID
    # ======================================

    @property
    def lastrowid(self):

        # PostgreSQL does not provide
        # SQLite's lastrowid directly.

        return None


# ==========================================
# GET DATABASE CONNECTION
# ==========================================

def get_db_connection():

    # ======================================
    # POSTGRESQL - RENDER
    # ======================================

    if DATABASE_URL:

        if psycopg2 is None:

            raise RuntimeError(
                "psycopg2-binary is not installed."
            )

        connection = psycopg2.connect(
            DATABASE_URL
        )

        return PostgreSQLConnection(
            connection
        )

    # ======================================
    # SQLITE - LOCAL DEVELOPMENT
    # ======================================

    os.makedirs(
        DATABASE_DIR,
        exist_ok=True
    )

    connection = sqlite3.connect(
        SQLITE_DATABASE_PATH
    )

    connection.row_factory = (
        sqlite3.Row
    )

    return connection


# ==========================================
# CREATE DATABASE TABLES
# ==========================================

def create_tables():

    connection = get_db_connection()

    try:

        # ==================================
        # DAILY ACTIVITIES
        # ==================================

        if DATABASE_URL:

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS daily_activities (

                    id SERIAL PRIMARY KEY,

                    date TEXT NOT NULL,

                    study_hours DOUBLE PRECISION NOT NULL,

                    exercise_minutes DOUBLE PRECISION NOT NULL,

                    water_glasses DOUBLE PRECISION NOT NULL,

                    sleep_hours DOUBLE PRECISION NOT NULL,

                    screen_time_hours DOUBLE PRECISION NOT NULL,

                    reading_minutes DOUBLE PRECISION NOT NULL,

                    mood DOUBLE PRECISION NOT NULL,

                    energy DOUBLE PRECISION NOT NULL,

                    reflection TEXT

                )
                """
            )

        else:

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS daily_activities (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    date TEXT NOT NULL,

                    study_hours REAL NOT NULL,

                    exercise_minutes REAL NOT NULL,

                    water_glasses REAL NOT NULL,

                    sleep_hours REAL NOT NULL,

                    screen_time_hours REAL NOT NULL,

                    reading_minutes REAL NOT NULL,

                    mood REAL NOT NULL,

                    energy REAL NOT NULL,

                    reflection TEXT

                )
                """
            )

        # ==================================
        # ML PREDICTIONS
        # ==================================

        if DATABASE_URL:

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS ml_predictions (

                    id SERIAL PRIMARY KEY,

                    activity_id INTEGER,

                    prediction_date TEXT NOT NULL,

                    predicted_study_hours DOUBLE PRECISION NOT NULL,

                    actual_study_hours DOUBLE PRECISION,

                    prediction_error DOUBLE PRECISION,

                    model_name TEXT,

                    FOREIGN KEY (
                        activity_id
                    )
                    REFERENCES daily_activities(id)

                )
                """
            )

        else:

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS ml_predictions (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    activity_id INTEGER,

                    prediction_date TEXT NOT NULL,

                    predicted_study_hours REAL NOT NULL,

                    actual_study_hours REAL,

                    prediction_error REAL,

                    model_name TEXT,

                    FOREIGN KEY (
                        activity_id
                    )
                    REFERENCES daily_activities(id)

                )
                """
            )

        # ==================================
        # GOALS
        # ==================================

        if DATABASE_URL:

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS goals (

                    id SERIAL PRIMARY KEY,

                    goal_type TEXT NOT NULL,

                    target_value DOUBLE PRECISION NOT NULL,

                    period TEXT NOT NULL,

                    created_at TIMESTAMP
                        DEFAULT CURRENT_TIMESTAMP

                )
                """
            )

        else:

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS goals (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    goal_type TEXT NOT NULL,

                    target_value REAL NOT NULL,

                    period TEXT NOT NULL,

                    created_at TIMESTAMP
                        DEFAULT CURRENT_TIMESTAMP

                )
                """
            )

        # ==================================
        # COMMIT
        # ==================================

        connection.commit()

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


# ==========================================
# INITIALIZE DATABASE
# ==========================================

create_tables()


# ==========================================
# DIRECT EXECUTION
# ==========================================

if __name__ == "__main__":

    print(
        "Database tables created successfully!"
    )
