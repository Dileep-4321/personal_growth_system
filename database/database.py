
import os
import sqlite3
from urllib.parse import urlparse

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
except ImportError:
    psycopg2 = None
    RealDictCursor = None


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

# Render will provide this variable.
# Locally, if it doesn't exist, SQLite is used.
DATABASE_URL = os.getenv("DATABASE_URL")


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_db_connection():

    # --------------------------------------
    # PostgreSQL
    # --------------------------------------

    if DATABASE_URL:

        if psycopg2 is None:
            raise RuntimeError(
                "psycopg2 is required when DATABASE_URL is set."
            )

        connection = psycopg2.connect(
            DATABASE_URL,
            cursor_factory=RealDictCursor
        )

        return connection


    # --------------------------------------
    # Local SQLite fallback
    # --------------------------------------

    os.makedirs(
        DATABASE_DIR,
        exist_ok=True
    )

    connection = sqlite3.connect(
        SQLITE_DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# DATABASE PLACEHOLDER HELPER
# ==========================================

def db_placeholder():

    if DATABASE_URL:
        return "%s"

    return "?"


# ==========================================
# SQL ADAPTER
# ==========================================

def adapt_query(query):

    if not DATABASE_URL:
        return query

    return query.replace(
        "?",
        "%s"
    )


# ==========================================
# CREATE DATABASE TABLES
# ==========================================

def create_tables():

    connection = get_db_connection()

    cursor = connection.cursor()

    # ======================================
    # DAILY ACTIVITIES
    # ======================================

    if DATABASE_URL:

        cursor.execute(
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

        cursor.execute(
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


    # ======================================
    # ML PREDICTIONS
    # ======================================

    if DATABASE_URL:

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS ml_predictions (

                id SERIAL PRIMARY KEY,

                activity_id INTEGER,

                prediction_date TEXT NOT NULL,

                predicted_study_hours DOUBLE PRECISION NOT NULL,

                actual_study_hours DOUBLE PRECISION,

                prediction_error DOUBLE PRECISION,

                model_name TEXT,

                FOREIGN KEY (activity_id)
                    REFERENCES daily_activities(id)

            )
            """
        )

    else:

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS ml_predictions (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                activity_id INTEGER,

                prediction_date TEXT NOT NULL,

                predicted_study_hours REAL NOT NULL,

                actual_study_hours REAL,

                prediction_error REAL,

                model_name TEXT,

                FOREIGN KEY (activity_id)
                    REFERENCES daily_activities(id)

            )
            """
        )


    # ======================================
    # GOALS
    # ======================================

    if DATABASE_URL:

        cursor.execute(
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

        cursor.execute(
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


    connection.commit()

    cursor.close()

    connection.close()


# ==========================================
# INITIALIZE DATABASE
# ==========================================

if __name__ == "__main__":

    create_tables()

    print(
        "Database tables created successfully!"
    )

