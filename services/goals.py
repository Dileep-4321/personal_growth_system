# ==========================================
# GOAL ANALYSIS SERVICE
# ==========================================


# ==========================================
# GOAL STATUS
# ==========================================

def get_goal_status(progress):

    progress = float(progress)

    if progress >= 90:

        return {
            "status": "Excellent",
            "icon": "🟢",
            "message": "You are performing extremely well."
        }

    elif progress >= 70:

        return {
            "status": "On Track",
            "icon": "🟢",
            "message": "You are making good progress toward your goal."
        }

    elif progress >= 40:

        return {
            "status": "Needs Improvement",
            "icon": "🟡",
            "message": "You are progressing, but more consistency is needed."
        }

    else:

        return {
            "status": "Behind Target",
            "icon": "🔴",
            "message": "You are currently below your target."
        }


# ==========================================
# GOAL RECOMMENDATION
# ==========================================

def generate_goal_recommendation(
    goal_type,
    progress,
    target_value,
    current_value
):

    progress = float(progress)
    target_value = float(target_value)
    current_value = float(current_value)

    if progress >= 90:

        return (
            f"Excellent work! Keep maintaining "
            f"your {goal_type} routine."
        )

    elif progress >= 70:

        remaining = max(
            0,
            target_value - current_value
        )

        return (
            f"You are close to your {goal_type} "
            f"target. Try to improve by "
            f"{remaining:.1f} more units."
        )

    elif progress >= 40:

        return (
            f"Your {goal_type} goal needs more "
            f"consistency. Try to gradually "
            f"increase your daily effort."
        )

    return (
        f"Your {goal_type} progress is currently "
        f"low. Focus on building a small and "
        f"consistent routine first."
    )


# ==========================================
# ANALYZE ONE GOAL
# ==========================================

def analyze_goal(goal):

    progress = float(
        goal.get(
            "progress",
            0
        )
    )

    goal_type = goal.get(
        "goal_type",
        "goal"
    )

    target_value = float(
        goal.get(
            "target_value",
            0
        )
    )

    current_value = float(
        goal.get(
            "current_value",
            0
        )
    )

    status = get_goal_status(
        progress
    )

    recommendation = generate_goal_recommendation(
        goal_type,
        progress,
        target_value,
        current_value
    )

    result = dict(goal)

    result["status"] = status["status"]

    result["status_icon"] = status["icon"]

    result["status_message"] = status["message"]

    result["recommendation"] = recommendation

    return result


# ==========================================
# ANALYZE ALL GOALS
# ==========================================

def analyze_all_goals(goals):

    analyzed_goals = []

    for goal in goals:

        analyzed_goals.append(
            analyze_goal(goal)
        )

    return analyzed_goals


# ==========================================
# GOAL ACHIEVEMENT SCORE
# ==========================================

def calculate_goal_achievement_score(
    goals
):

    if not goals:

        return 0

    total_progress = 0

    for goal in goals:

        total_progress += float(
            goal.get(
                "progress",
                0
            )
        )

    score = (
        total_progress
        /
        len(goals)
    )

    score = min(
        100,
        max(
            0,
            score
        )
    )

    return round(
        score
    )


# ==========================================
# GOAL SCORE STATUS
# ==========================================

def get_goal_score_status(
    score
):

    score = float(score)

    if score >= 90:

        return {
            "status": "Excellent",
            "icon": "🟢",
            "message":
                "You are achieving your goals exceptionally well."
        }

    elif score >= 70:

        return {
            "status": "Good Progress",
            "icon": "🟢",
            "message":
                "You are making strong progress toward your goals."
        }

    elif score >= 40:

        return {
            "status": "Needs Improvement",
            "icon": "🟡",
            "message":
                "Your goals are progressing, but consistency can improve."
        }

    else:

        return {
            "status": "Needs Attention",
            "icon": "🔴",
            "message":
                "Focus on small, consistent actions toward your goals."
        }


# ==========================================
# COMPLETE GOAL SUMMARY
# ==========================================

def generate_goal_summary(
    goals
):

    if not goals:

        return {

            "total": 0,

            "excellent": 0,

            "on_track": 0,

            "needs_improvement": 0,

            "behind": 0,

            "average_progress": 0,

            "achievement_score": 0,

            "score_status": "No Goals",

            "score_icon": "⚪",

            "score_message":
                "Create a goal to start tracking your achievement."

        }


    excellent = 0

    on_track = 0

    needs_improvement = 0

    behind = 0

    total_progress = 0


    for goal in goals:

        progress = float(
            goal.get(
                "progress",
                0
            )
        )

        total_progress += progress


        if progress >= 90:

            excellent += 1

        elif progress >= 70:

            on_track += 1

        elif progress >= 40:

            needs_improvement += 1

        else:

            behind += 1


    average_progress = (
        total_progress
        /
        len(goals)
    )


    achievement_score = (
        calculate_goal_achievement_score(
            goals
        )
    )


    score_status = (
        get_goal_score_status(
            achievement_score
        )
    )


    return {

        "total": len(goals),

        "excellent": excellent,

        "on_track": on_track,

        "needs_improvement":
            needs_improvement,

        "behind": behind,

        "average_progress":
            round(
                average_progress,
                1
            ),

        "achievement_score":
            achievement_score,

        "score_status":
            score_status["status"],

        "score_icon":
            score_status["icon"],

        "score_message":
            score_status["message"]

    }