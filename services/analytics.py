import statistics
from datetime import datetime, timedelta


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def safe_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def average(values):
    if not values:
        return 0
    return sum(values) / len(values)


# ==========================================
# AVERAGES
# ==========================================

def calculate_averages(activities):

    if not activities:
        return {
            "study": 0,
            "exercise": 0,
            "water": 0,
            "sleep": 0,
            "screen_time": 0,
            "reading": 0,
            "mood": 0,
            "energy": 0
        }

    return {
        "study": average([
            safe_float(x["study_hours"])
            for x in activities
        ]),

        "exercise": average([
            safe_float(x["exercise_minutes"])
            for x in activities
        ]),

        "water": average([
            safe_float(x["water_glasses"])
            for x in activities
        ]),

        "sleep": average([
            safe_float(x["sleep_hours"])
            for x in activities
        ]),

        "screen_time": average([
            safe_float(x["screen_time_hours"])
            for x in activities
        ]),

        "reading": average([
            safe_float(x["reading_minutes"])
            for x in activities
        ]),

        "mood": average([
            safe_float(x["mood"])
            for x in activities
        ]),

        "energy": average([
            safe_float(x["energy"])
            for x in activities
        ])
    }


# ==========================================
# GROWTH SCORES
# ==========================================

def calculate_growth_scores(activities):

    if not activities:
        return {
            "study": 0,
            "fitness": 0,
            "sleep": 0,
            "self_improvement": 0,
            "overall": 0
        }

    avg = calculate_averages(activities)

    study_score = min(
        100,
        (avg["study"] / 8) * 100
    )

    fitness_score = min(
        100,
        (avg["exercise"] / 60) * 100
    )

    sleep_difference = abs(
        avg["sleep"] - 8
    )

    sleep_score = max(
        0,
        100 - sleep_difference * 20
    )

    reading_score = min(
        100,
        (avg["reading"] / 30) * 100
    )

    mood_score = min(
        100,
        (avg["mood"] / 10) * 100
    )

    energy_score = min(
        100,
        (avg["energy"] / 10) * 100
    )

    self_improvement = average([
        reading_score,
        mood_score,
        energy_score
    ])

    overall = average([
        study_score,
        fitness_score,
        sleep_score,
        self_improvement
    ])

    return {
        "study": round(study_score, 2),
        "fitness": round(fitness_score, 2),
        "sleep": round(sleep_score, 2),
        "self_improvement":
            round(self_improvement, 2),
        "overall":
            round(overall, 2)
    }


# ==========================================
# STUDY IMPROVEMENT
# ==========================================

def calculate_study_improvement(activities):

    if len(activities) < 2:
        return 0

    values = [
        safe_float(x["study_hours"])
        for x in activities
    ]

    midpoint = len(values) // 2

    first = values[:midpoint]
    second = values[midpoint:]

    first_avg = average(first)
    second_avg = average(second)

    if first_avg == 0:
        return 0

    improvement = (
        (second_avg - first_avg)
        / first_avg
    ) * 100

    return round(improvement, 2)


# ==========================================
# BASIC INSIGHTS
# ==========================================

def generate_basic_insights(activities):

    if not activities:
        return {
            "positive":
                "Start tracking your daily activities.",

            "warning":
                "There is not enough data yet.",

            "recommendation":
                "Complete your first daily check-in.",

            "focus":
                "Build a consistent tracking habit."
        }

    avg = calculate_averages(activities)

    if avg["study"] >= 4:
        positive = (
            f"Your average study time is "
            f"{avg['study']:.1f} hours. "
            "Keep maintaining this consistency."
        )

    elif avg["exercise"] >= 30:
        positive = (
            f"You are averaging "
            f"{avg['exercise']:.0f} minutes "
            "of exercise. Good work."
        )

    elif avg["sleep"] >= 7:
        positive = (
            f"Your average sleep is "
            f"{avg['sleep']:.1f} hours."
        )

    else:
        positive = (
            "You have started tracking your "
            "personal growth consistently."
        )

    if avg["screen_time"] > 6:
        warning = (
            f"Your average screen time is "
            f"{avg['screen_time']:.1f} hours. "
            "Consider reducing unnecessary usage."
        )

    elif avg["sleep"] < 6:
        warning = (
            f"Your average sleep is only "
            f"{avg['sleep']:.1f} hours. "
            "Improving sleep may help your energy."
        )

    elif avg["exercise"] < 20:
        warning = (
            "Your exercise level is relatively low."
        )

    else:
        warning = (
            "No major warning detected from "
            "your current activity data."
        )

    if avg["study"] < 3:
        recommendation = (
            "Try adding one focused study session "
            "to your daily routine."
        )

    elif avg["sleep"] < 7:
        recommendation = (
            "Prioritize a more consistent sleep schedule."
        )

    elif avg["exercise"] < 30:
        recommendation = (
            "Try adding at least 20–30 minutes "
            "of physical activity."
        )

    else:
        recommendation = (
            "Maintain your current routine and "
            "focus on consistency."
        )

    if avg["study"] < 3:
        focus = "Increase focused study time."

    elif avg["sleep"] < 7:
        focus = "Improve sleep consistency."

    elif avg["exercise"] < 30:
        focus = "Increase physical activity."

    elif avg["screen_time"] > 6:
        focus = "Reduce unnecessary screen time."

    else:
        focus = "Maintain your current habits."

    return {
        "positive": positive,
        "warning": warning,
        "recommendation": recommendation,
        "focus": focus
    }


# ==========================================
# RELATIONSHIPS
# ==========================================

def analyze_relationships(activities):

    if len(activities) < 2:
        return {
            "sleep_mood":
                "Not enough data yet.",

            "sleep_energy":
                "Not enough data yet.",

            "screen_sleep":
                "Not enough data yet.",

            "study_energy":
                "Not enough data yet."
        }

    sleep = [
        safe_float(x["sleep_hours"])
        for x in activities
    ]

    mood = [
        safe_float(x["mood"])
        for x in activities
    ]

    energy = [
        safe_float(x["energy"])
        for x in activities
    ]

    screen = [
        safe_float(x["screen_time_hours"])
        for x in activities
    ]

    study = [
        safe_float(x["study_hours"])
        for x in activities
    ]

    def correlation(first, second):

        try:
            return statistics.correlation(
                first,
                second
            )
        except Exception:
            return 0

    sleep_mood_corr = correlation(
        sleep,
        mood
    )

    sleep_energy_corr = correlation(
        sleep,
        energy
    )

    screen_sleep_corr = correlation(
        screen,
        sleep
    )

    study_energy_corr = correlation(
        study,
        energy
    )

    if sleep_mood_corr > 0.3:
        sleep_mood = (
            "Higher sleep tends to be associated "
            "with better mood in your data."
        )

    elif sleep_mood_corr < -0.3:
        sleep_mood = (
            "Your data shows an inverse relationship "
            "between sleep and mood."
        )

    else:
        sleep_mood = (
            "No strong relationship between sleep "
            "and mood is visible yet."
        )

    if sleep_energy_corr > 0.3:
        sleep_energy = (
            "Better sleep tends to coincide "
            "with higher energy."
        )

    elif sleep_energy_corr < -0.3:
        sleep_energy = (
            "Your data shows an inverse relationship "
            "between sleep and energy."
        )

    else:
        sleep_energy = (
            "No strong sleep-energy relationship "
            "is visible yet."
        )

    if screen_sleep_corr < -0.3:
        screen_sleep = (
            "Higher screen time tends to coincide "
            "with lower sleep duration."
        )

    elif screen_sleep_corr > 0.3:
        screen_sleep = (
            "Your data shows screen time and sleep "
            "moving in the same direction."
        )

    else:
        screen_sleep = (
            "No strong relationship between screen "
            "time and sleep is visible yet."
        )

    if study_energy_corr > 0.3:
        study_energy = (
            "Higher study time tends to coincide "
            "with higher energy."
        )

    elif study_energy_corr < -0.3:
        study_energy = (
            "Higher study time tends to coincide "
            "with lower energy."
        )

    else:
        study_energy = (
            "No strong study-energy relationship "
            "is visible yet."
        )

    return {
        "sleep_mood": sleep_mood,
        "sleep_energy": sleep_energy,
        "screen_sleep": screen_sleep,
        "study_energy": study_energy
    }


# ==========================================
# WEEKLY REPORT
# ==========================================

def generate_weekly_report(activities):

    recent = activities[-7:]

    if not recent:
        return {
            "days": 0,
            "study": 0,
            "exercise": 0,
            "sleep": 0,
            "mood": 0,
            "screen_time": 0
        }

    return {
        "days": len(recent),

        "study": round(
            sum(
                safe_float(
                    x["study_hours"]
                )
                for x in recent
            ),
            2
        ),

        "exercise": round(
            sum(
                safe_float(
                    x["exercise_minutes"]
                )
                for x in recent
            ),
            2
        ),

        "sleep": round(
            average([
                safe_float(
                    x["sleep_hours"]
                )
                for x in recent
            ]),
            2
        ),

        "mood": round(
            average([
                safe_float(
                    x["mood"]
                )
                for x in recent
            ]),
            2
        ),

        "screen_time": round(
            average([
                safe_float(
                    x["screen_time_hours"]
                )
                for x in recent
            ]),
            2
        )
    }


# ==========================================
# GROWTH STATUS
# ==========================================

def calculate_growth_status(activities):

    if len(activities) < 2:

        score = calculate_growth_scores(
            activities
        )["overall"]

        return {
            "status":
                "Getting Started",

            "message":
                "Keep tracking your activities.",

            "previous_score": 0,

            "current_score":
                round(score),

            "change": 0
        }

    midpoint = len(activities) // 2

    previous = activities[:midpoint]

    current = activities[midpoint:]

    previous_score = (
        calculate_growth_scores(
            previous
        )["overall"]
    )

    current_score = (
        calculate_growth_scores(
            current
        )["overall"]
    )

    change = (
        current_score
        -
        previous_score
    )

    if change >= 5:

        status = "Improving"

        message = (
            "Your recent performance is improving "
            "compared with your earlier records."
        )

    elif change <= -5:

        status = "Declining"

        message = (
            "Your recent performance has declined. "
            "Review your habits and focus on consistency."
        )

    else:

        status = "Stable"

        message = (
            "Your performance is relatively stable."
        )

    return {
        "status": status,
        "message": message,
        "previous_score":
            round(previous_score),
        "current_score":
            round(current_score),
        "change":
            round(change, 2)
    }


# ==========================================
# TRENDS
# ==========================================

def calculate_trends(activities):

    if len(activities) < 2:

        return {
            "study": "Not enough data",
            "exercise": "Not enough data",
            "sleep": "Not enough data",
            "mood": "Not enough data",
            "screen_time": "Not enough data"
        }

    midpoint = len(activities) // 2

    first = activities[:midpoint]

    second = activities[midpoint:]

    def trend(key):

        first_avg = average([
            safe_float(x[key])
            for x in first
        ])

        second_avg = average([
            safe_float(x[key])
            for x in second
        ])

        difference = (
            second_avg
            -
            first_avg
        )

        if difference > 0.1:
            return "Increasing"

        elif difference < -0.1:
            return "Decreasing"

        return "Stable"

    return {
        "study":
            trend("study_hours"),

        "exercise":
            trend("exercise_minutes"),

        "sleep":
            trend("sleep_hours"),

        "mood":
            trend("mood"),

        "screen_time":
            trend("screen_time_hours")
    }


# ==========================================
# DAILY PRIORITY
# ==========================================

def generate_daily_priority(
    activities,
    goals=None,
    predicted_study_hours=None
):

    if not activities:

        return {
            "priority":
                "Start Daily Tracking",

            "level":
                "HIGH",

            "icon":
                "🎯",

            "reason":
                "There is not enough activity data yet.",

            "action":
                "Complete your first daily check-in."
        }

    avg = calculate_averages(
        activities
    )

    weakest_goal = None

    lowest_progress = 101


    if goals:

        for goal in goals:

            progress = safe_float(
                goal.get(
                    "progress",
                    0
                )
            )

            if progress < lowest_progress:

                lowest_progress = progress

                weakest_goal = goal


    if weakest_goal is not None:

        goal_type = weakest_goal.get(
            "goal_type",
            "goal"
        )


        if lowest_progress < 40:

            return {
                "priority":
                    f"Improve {goal_type}",

                "level":
                    "HIGH",

                "icon":
                    "🔴",

                "reason":
                    (
                        f"Your {goal_type} goal is "
                        f"only {lowest_progress:.0f}% complete."
                    ),

                "action":
                    (
                        f"Take one specific action today "
                        f"to improve your {goal_type} performance."
                    )
            }


        elif lowest_progress < 70:

            return {
                "priority":
                    f"Strengthen {goal_type}",

                "level":
                    "MEDIUM",

                "icon":
                    "🟡",

                "reason":
                    (
                        f"Your {goal_type} goal is at "
                        f"{lowest_progress:.0f}%."
                    ),

                "action":
                    (
                        f"Increase your {goal_type} effort "
                        "gradually today."
                    )
            }


    if avg["study"] < 3:

        return {
            "priority":
                "Increase Study Consistency",

            "level":
                "HIGH",

            "icon":
                "📚",

            "reason":
                (
                    f"Your recent average study time "
                    f"is only {avg['study']:.1f} hours."
                ),

            "action":
                (
                    "Complete one focused 60–90 minute "
                    "study session today."
                )
        }


    if avg["sleep"] < 6.5:

        return {
            "priority":
                "Improve Sleep",

            "level":
                "HIGH",

            "icon":
                "😴",

            "reason":
                (
                    f"Your average sleep is "
                    f"{avg['sleep']:.1f} hours."
                ),

            "action":
                (
                    "Aim for a consistent bedtime "
                    "and sufficient sleep tonight."
                )
        }


    if avg["exercise"] < 20:

        return {
            "priority":
                "Increase Physical Activity",

            "level":
                "MEDIUM",

            "icon":
                "🏋️",

            "reason":
                (
                    f"Your average exercise is "
                    f"{avg['exercise']:.0f} minutes."
                ),

            "action":
                (
                    "Add at least 20 minutes of "
                    "physical activity today."
                )
        }


    if avg["screen_time"] > 6:

        return {
            "priority":
                "Reduce Screen Time",

            "level":
                "MEDIUM",

            "icon":
                "📱",

            "reason":
                (
                    f"Your average screen time is "
                    f"{avg['screen_time']:.1f} hours."
                ),

            "action":
                (
                    "Replace one unnecessary screen "
                    "session with a productive activity."
                )
        }


    if predicted_study_hours is not None:

        return {
            "priority":
                "Maintain Study Momentum",

            "level":
                "LOW",

            "icon":
                "🔥",

            "reason":
                (
                    f"Your ML model predicts about "
                    f"{safe_float(predicted_study_hours):.2f} "
                    "study hours."
                ),

            "action":
                (
                    "Try to meet or slightly exceed "
                    "your predicted study time."
                )
        }


    return {
        "priority":
            "Maintain Consistency",

        "level":
            "LOW",

        "icon":
            "✅",

        "reason":
            "Your current habits are reasonably balanced.",

        "action":
            "Maintain your routine and avoid breaking consistency."
    }


# ==========================================
# STREAK CALCULATION
# ==========================================

def calculate_streak(activities):

    if not activities:

        return {
            "current_streak": 0,
            "best_streak": 0,
            "check_in_days": 0
        }


    dates = set()


    for activity in activities:

        date_value = activity.get(
            "date"
        )

        if not date_value:
            continue


        try:

            date_obj = datetime.strptime(
                str(date_value),
                "%Y-%m-%d"
            ).date()

            dates.add(
                date_obj
            )

        except ValueError:

            continue


    if not dates:

        return {
            "current_streak": 0,
            "best_streak": 0,
            "check_in_days": 0
        }


    sorted_dates = sorted(
        dates
    )


    # ======================================
    # BEST STREAK
    # ======================================

    best_streak = 1

    running_streak = 1


    for index in range(
        1,
        len(sorted_dates)
    ):

        difference = (
            sorted_dates[index]
            -
            sorted_dates[index - 1]
        ).days


        if difference == 1:

            running_streak += 1

        else:

            running_streak = 1


        if running_streak > best_streak:

            best_streak = running_streak


    # ======================================
    # CURRENT STREAK
    # ======================================

    today = datetime.now().date()


    if today in dates:

        current_date = today

    elif today - timedelta(days=1) in dates:

        current_date = (
            today -
            timedelta(days=1)
        )

    else:

        current_date = None


    current_streak = 0


    if current_date is not None:

        while current_date in dates:

            current_streak += 1

            current_date -= timedelta(
                days=1
            )


    return {

        "current_streak":
            current_streak,

        "best_streak":
            best_streak,

        "check_in_days":
            len(dates)

    }


# ==========================================
# INTELLIGENT COACH
# ==========================================

def generate_intelligent_coach(
    activities,
    predicted_study_hours=None,
    goals=None
):

    if not activities:

        return {
            "summary":
                "Start tracking your daily activities "
                "to receive personalized coaching.",

            "priority":
                "Start Daily Tracking",

            "action":
                "Complete your first check-in today."
        }


    scores = calculate_growth_scores(
        activities
    )


    daily_priority = generate_daily_priority(

        activities,

        goals,

        predicted_study_hours

    )


    if scores["overall"] >= 80:

        summary = (
            "Your overall growth performance is strong. "
            "Focus on maintaining consistency."
        )

    elif scores["overall"] >= 60:

        summary = (
            "You are making reasonable progress. "
            "Focus on the area highlighted in today's priority."
        )

    else:

        summary = (
            "Several areas need attention. "
            "Focus on one small improvement at a time."
        )


    if predicted_study_hours is not None:

        summary += (
            f" Your current ML prediction is "
            f"{safe_float(predicted_study_hours):.2f} "
            "study hours."
        )


    return {

        "summary": summary,

        "priority":
            (
                f"{daily_priority['icon']} "
                f"{daily_priority['priority']} "
                f"({daily_priority['level']})"
            ),

        "action":
            daily_priority["action"]

    }