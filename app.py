
import os

from flask import Flask, render_template, request, redirect, url_for
from database.database import (
    create_tables,
    get_db_connection
)
from services.analytics import (
    calculate_averages,
    calculate_growth_scores,
    calculate_study_improvement,
    generate_basic_insights,
    analyze_relationships,
    generate_weekly_report,
    calculate_growth_status,
    calculate_trends,
    generate_intelligent_coach,
    calculate_streak
)

from services.ml_model import (
    predict_from_latest_activity,
    get_model_performance,
    train_model
)

from services.goals import (
    analyze_all_goals,
    generate_goal_summary
)


app = Flask(__name__)

create_tables()


# ==========================================
# HOME
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# DAILY CHECK-IN
# ==========================================

@app.route("/daily-checkin", methods=["GET", "POST"])
def daily_checkin():

    if request.method == "POST":

        try:
            date = request.form["date"].strip()
            study_hours = float(request.form["study_hours"])
            exercise_minutes = float(request.form["exercise_minutes"])
            # The form sends water in litres.
            # Keep the existing database column (water_glasses)
            # by converting litres to approximately 250 ml glasses.
            water_liters = float(request.form["water_liters"])
            water_glasses = water_liters * 4
            sleep_hours = float(request.form["sleep_hours"])
            screen_time_hours = float(request.form["screen_time_hours"])
            reading_minutes = float(request.form["reading_minutes"])
            mood = float(request.form["mood"])
            energy = float(request.form["energy"])
            reflection = request.form.get("reflection", "").strip()
            if not date:
                raise ValueError("Date is required")
        except (KeyError, TypeError, ValueError) as exc:
            app.logger.warning("Invalid daily check-in submission: %s", exc)
            return render_template("daily_checkin.html", error="Please provide valid numeric values for all required fields."), 400


        connection = get_db_connection()


        cursor = connection.execute(
            """
            INSERT INTO daily_activities (
                date,
                study_hours,
                exercise_minutes,
                water_glasses,
                sleep_hours,
                screen_time_hours,
                reading_minutes,
                mood,
                energy,
                reflection
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                date,
                study_hours,
                exercise_minutes,
                water_glasses,
                sleep_hours,
                screen_time_hours,
                reading_minutes,
                mood,
                energy,
                reflection
            )
        )


        activity_id = cursor.lastrowid

        connection.commit()

        connection.close()


        # ======================================
        # TRAIN MODEL
        # ======================================

        try:

            result = train_model()

            app.logger.info(
                "Automatic ML training: %s",
                result
            )

        except Exception as error:

            app.logger.warning(
                "ML training error: %s",
                error
            )


        # ======================================
        # GET ACTIVITIES
        # ======================================

        connection = get_db_connection()


        activities = connection.execute(
            """
            SELECT *
            FROM daily_activities
            ORDER BY date ASC
            """
        ).fetchall()


        connection.close()


        activities = [
            dict(activity)
            for activity in activities
        ]


        # ======================================
        # ML PREDICTION
        # ======================================

        predicted_study_hours = (
            predict_from_latest_activity(
                activities
            )
        )


        # ======================================
        # SAVE PREDICTION
        # ======================================

        if predicted_study_hours is not None:

            try:

                connection = get_db_connection()


                performance = (
                    get_model_performance()
                )


                model_name = (
                    performance.get("model")
                    or "Unknown"
                )


                connection.execute(
                    """
                    INSERT INTO ml_predictions (
                        activity_id,
                        prediction_date,
                        predicted_study_hours,
                        actual_study_hours,
                        prediction_error,
                        model_name
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        activity_id,
                        date,
                        predicted_study_hours,
                        float(study_hours),
                        abs(
                            predicted_study_hours
                            -
                            float(study_hours)
                        ),
                        model_name
                    )
                )


                connection.commit()

                connection.close()


            except Exception as error:

                app.logger.warning(
                    "Prediction save error: %s",
                    error
                )


        return redirect(
            url_for("daily_checkin")
        )


    return render_template(
        "daily_checkin.html"
    )


# ==========================================
# RECORDS
# ==========================================

@app.route("/records")
def records():

    connection = get_db_connection()


    activities = connection.execute(
        """
        SELECT *
        FROM daily_activities
        ORDER BY date DESC
        """
    ).fetchall()


    connection.close()


    activities = [
        dict(activity)
        for activity in activities
    ]


    return render_template(
        "records.html",
        activities=activities
    )


# ==========================================
# PREDICTION HISTORY
# ==========================================

@app.route("/prediction-history")
def prediction_history():

    connection = get_db_connection()


    predictions = connection.execute(
        """
        SELECT *
        FROM ml_predictions
        ORDER BY prediction_date DESC
        """
    ).fetchall()


    connection.close()


    predictions = [
        dict(prediction)
        for prediction in predictions
    ]


    return render_template(
        "prediction_history.html",
        predictions=predictions
    )


# ==========================================
# ANALYZED GOALS
# ==========================================

def get_analyzed_goals():

    connection = get_db_connection()


    goals_data = connection.execute(
        """
        SELECT *
        FROM goals
        ORDER BY id DESC
        """
    ).fetchall()


    activities = connection.execute(
        """
        SELECT *
        FROM daily_activities
        ORDER BY date ASC
        """
    ).fetchall()


    connection.close()


    activities = [
        dict(activity)
        for activity in activities
    ]


    goals_list = []


    for goal in goals_data:

        goal = dict(goal)

        goal_type = goal["goal_type"]

        period = goal["period"]

        target = float(
            goal["target_value"]
        )


        if period == "daily":

            selected = activities[-1:]

        else:

            selected = activities[-7:]


        values = []


        for item in selected:

            if goal_type == "study":

                values.append(
                    float(
                        item["study_hours"]
                    )
                )

            elif goal_type == "exercise":

                values.append(
                    float(
                        item["exercise_minutes"]
                    )
                )

            elif goal_type == "sleep":

                values.append(
                    float(
                        item["sleep_hours"]
                    )
                )

            elif goal_type == "water":

                values.append(
                    float(
                        item["water_glasses"]
                    )
                )

            elif goal_type == "reading":

                values.append(
                    float(
                        item["reading_minutes"]
                    )
                )

            elif goal_type == "mood":

                values.append(
                    float(
                        item["mood"]
                    )
                )

            elif goal_type == "energy":

                values.append(
                    float(
                        item["energy"]
                    )
                )


        if values:

            current = (
                sum(values)
                /
                len(values)
            )

        else:

            current = 0


        if target > 0:

            progress = (
                current
                /
                target
            ) * 100

        else:

            progress = 0


        progress = min(
            100,
            max(
                0,
                progress
            )
        )


        goal["current_value"] = round(
            current,
            2
        )


        goal["progress"] = round(
            progress
        )


        goals_list.append(goal)


    return analyze_all_goals(
        goals_list
    )


# ==========================================
# GOALS
# ==========================================

@app.route("/goals", methods=["GET", "POST"])
def goals():

    if request.method == "POST":

        try:
            goal_type = request.form["goal_type"].strip()
            target_value = float(request.form["target_value"])
            period = request.form["period"].strip()
            if not goal_type or not period or target_value <= 0:
                raise ValueError("Invalid goal parameters")
        except (KeyError, TypeError, ValueError) as exc:
            app.logger.warning("Invalid goal submission: %s", exc)
            return redirect(url_for("goals")), 400


        connection = get_db_connection()


        connection.execute(
            """
            INSERT INTO goals (
                goal_type,
                target_value,
                period
            )
            VALUES (?, ?, ?)
            """,
            (
                goal_type,
                target_value,
                period
            )
        )


        connection.commit()

        connection.close()


        return redirect(
            url_for("goals")
        )


    analyzed_goals = (
        get_analyzed_goals()
    )


    goal_summary = (
        generate_goal_summary(
            analyzed_goals
        )
    )


    return render_template(
        "goals.html",
        goals=analyzed_goals,
        goal_summary=goal_summary
    )


# ==========================================
# DELETE GOAL
# ==========================================

@app.route(
    "/goals/delete/<int:goal_id>",
    methods=["POST"]
)
def delete_goal(goal_id):

    connection = get_db_connection()


    connection.execute(
        """
        DELETE FROM goals
        WHERE id = ?
        """,
        (goal_id,)
    )


    connection.commit()

    connection.close()


    return redirect(
        url_for("goals")
    )


# ==========================================
# DASHBOARD
# ==========================================

@app.route("/dashboard")
def dashboard():

    connection = get_db_connection()


    activities = connection.execute(
        """
        SELECT *
        FROM daily_activities
        ORDER BY date ASC
        """
    ).fetchall()


    connection.close()


    activities = [
        dict(activity)
        for activity in activities
    ]


    # ======================================
    # STREAK
    # ======================================

    streak = calculate_streak(
        activities
    )


    # ======================================
    # GOALS
    # ======================================

    goals_list = (
        get_analyzed_goals()
    )


    goal_summary = (
        generate_goal_summary(
            goals_list
        )
    )


    # ======================================
    # ML
    # ======================================

    model_performance = (
        get_model_performance()
    )


    # ======================================
    # NO DATA
    # ======================================

    if not activities:

        return render_template(

            "dashboard.html",

            total_study=0,
            total_exercise=0,
            avg_sleep=0,
            total_days=0,
            avg_water=0,
            avg_screen=0,
            total_reading=0,
            avg_energy=0,

            study_score=0,
            fitness_score=0,
            sleep_score=0,
            self_score=0,
            overall_score=0,

            study_dates=[],
            study_hours=[],
            sleep_hours=[],
            mood_values=[],

            study_improvement=0,

            weekly_report={
                "days": 0,
                "study": 0,
                "exercise": 0,
                "sleep": 0,
                "mood": 0,
                "screen_time": 0
            },

            sleep_mood="Not enough data yet.",
            sleep_energy="Not enough data yet.",
            screen_sleep="Not enough data yet.",
            study_energy="Not enough data yet.",

            growth_status={
                "status": "Getting Started",
                "message":
                    "Keep tracking your activities.",
                "previous_score": 0,
                "current_score": 0,
                "change": 0
            },

            trends={
                "study": "Not enough data",
                "exercise": "Not enough data",
                "sleep": "Not enough data",
                "mood": "Not enough data",
                "screen_time": "Not enough data"
            },

            predicted_study_hours=None,

            model_performance=model_performance,

            goals=goals_list,

            goal_summary=goal_summary,

            current_streak=streak[
                "current_streak"
            ],

            best_streak=streak[
                "best_streak"
            ],

            check_in_days=streak[
                "check_in_days"
            ]

        )


    # ======================================
    # ANALYTICS
    # ======================================

    averages = calculate_averages(
        activities
    )


    scores = calculate_growth_scores(
        activities
    )


    study_improvement = (
        calculate_study_improvement(
            activities
        )
    )


    relationships = (
        analyze_relationships(
            activities
        )
    )


    weekly_report = (
        generate_weekly_report(
            activities
        )
    )


    growth_status = (
        calculate_growth_status(
            activities
        )
    )


    trends = calculate_trends(
        activities
    )


    predicted_study_hours = (
        predict_from_latest_activity(
            activities
        )
    )


    # ======================================
    # TOTALS
    # ======================================

    total_study = sum(
        float(
            item["study_hours"]
        )
        for item in activities
    )


    total_exercise = sum(
        float(
            item["exercise_minutes"]
        )
        for item in activities
    )


    total_reading = sum(
        float(
            item["reading_minutes"]
        )
        for item in activities
    )


    total_days = len(
        activities
    )


    # ======================================
    # CHART DATA
    # ======================================

    study_dates = [
        item["date"]
        for item in activities
    ]


    study_hours = [
        float(
            item["study_hours"]
        )
        for item in activities
    ]


    sleep_hours = [
        float(
            item["sleep_hours"]
        )
        for item in activities
    ]


    mood_values = [
        float(
            item["mood"]
        )
        for item in activities
    ]


    return render_template(

        "dashboard.html",

        total_study=round(
            total_study,
            1
        ),

        total_exercise=round(
            total_exercise
        ),

        avg_sleep=round(
            averages["sleep"],
            1
        ),

        total_days=total_days,

        avg_water=round(
            averages["water"],
            1
        ),

        avg_screen=round(
            averages["screen_time"],
            1
        ),

        total_reading=round(
            total_reading
        ),

        avg_energy=round(
            averages["energy"],
            1
        ),

        study_score=round(
            scores["study"]
        ),

        fitness_score=round(
            scores["fitness"]
        ),

        sleep_score=round(
            scores["sleep"]
        ),

        self_score=round(
            scores["self_improvement"]
        ),

        overall_score=round(
            scores["overall"]
        ),

        study_dates=study_dates,

        study_hours=study_hours,

        sleep_hours=sleep_hours,

        mood_values=mood_values,

        study_improvement=(
            study_improvement
        ),

        sleep_mood=relationships[
            "sleep_mood"
        ],

        sleep_energy=relationships[
            "sleep_energy"
        ],

        screen_sleep=relationships[
            "screen_sleep"
        ],

        study_energy=relationships[
            "study_energy"
        ],

        weekly_report=weekly_report,

        growth_status=growth_status,

        trends=trends,

        predicted_study_hours=(
            predicted_study_hours
        ),

        model_performance=(
            model_performance
        ),

        goals=goals_list,

        goal_summary=goal_summary,

        current_streak=streak[
            "current_streak"
        ],

        best_streak=streak[
            "best_streak"
        ],

        check_in_days=streak[
            "check_in_days"
        ]

    )


# ==========================================
# PERSONAL COACH
# ==========================================

@app.route("/coach")
def coach():

    connection = get_db_connection()


    activities = connection.execute(
        """
        SELECT *
        FROM daily_activities
        ORDER BY date ASC
        """
    ).fetchall()


    connection.close()


    activities = [
        dict(activity)
        for activity in activities
    ]


    goals_list = (
        get_analyzed_goals()
    )


    goal_summary = (
        generate_goal_summary(
            goals_list
        )
    )


    basic_insights = (
        generate_basic_insights(
            activities
        )
    )


    predicted_study_hours = (
        predict_from_latest_activity(
            activities
        )
    )


    intelligent_coach = (
        generate_intelligent_coach(

            activities,

            predicted_study_hours,

            goals_list

        )
    )


    streak = calculate_streak(
        activities
    )


    return render_template(

        "coach.html",

        positive_insight=(
            basic_insights[
                "positive"
            ]
        ),

        warning_insight=(
            basic_insights[
                "warning"
            ]
        ),

        recommendation=(
            basic_insights[
                "recommendation"
            ]
        ),

        daily_focus=(
            basic_insights[
                "focus"
            ]
        ),

        coach_summary=(
            intelligent_coach[
                "summary"
            ]
        ),

        coach_priority=(
            intelligent_coach[
                "priority"
            ]
        ),

        coach_action=(
            intelligent_coach[
                "action"
            ]
        ),

        predicted_study_hours=(
            predicted_study_hours
        ),

        goals=goals_list,

        goal_summary=goal_summary,

        current_streak=streak[
            "current_streak"
        ],

        best_streak=streak[
            "best_streak"
        ],

        check_in_days=streak[
            "check_in_days"
        ]

    )


# ==========================================
# RUN
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true",
        port=int(os.getenv("PORT", "5001"))
    )
