import sqlite3
import os


# ==========================================
# DATABASE PATH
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

DATABASE_PATH = os.path.join(
    DATABASE_DIR,
    "app.db"
)


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_db_connection():

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# CREATE DATABASE TABLES
# ==========================================

def create_tables():

    # Make sure database folder exists

    os.makedirs(
        DATABASE_DIR,
        exist_ok=True
    )


    connection = get_db_connection()


    # ======================================
    # DAILY ACTIVITIES
    # ======================================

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


    # ======================================
    # ML PREDICTIONS
    # ======================================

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


    # ======================================
    # GOALS
    # ======================================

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


    connection.commit()

    connection.close()


# ==========================================
# INITIALIZE DATABASE
# ==========================================

if __name__ == "__main__":

    create_tables()

    print(
        "Database tables created successfully!"
    )