from datetime import date, datetime, time, timedelta
from math import isfinite

from flask import Blueprint, request
from sqlalchemy import func

if __package__:
    from .extensions import db
    from .models import (
        DailyLog,
        Exercise,
        Exercise_Move,
        Food,
        Meal,
        Sleep,
        table_exercise_move,
    )
else:
    from extensions import db
    from models import (
        DailyLog,
        Exercise,
        Exercise_Move,
        Food,
        Meal,
        Sleep,
        table_exercise_move,
    )


api_blueprint = Blueprint("api", __name__)

MOOD_OPTIONS = ["bad", "poor", "average", "good", "great"]
SLEEP_TYPES = ["nap", "night"]
SLEEP_QUALITIES = ["bad", "poor", "good", "average", "great"]
MEAL_TYPES = ["breakfast", "lunch", "dinner", "snack"]
BODY_FOCUS_AREAS = ["upper body", "lower body", "core", "full body", "cardio"]

measured_totals = (
    "steps",
    "water_liters",
    "total_sleep_minutes",
    "total_calories_consumed",
    "total_protein_g",
    "total_carbs_g",
    "total_fat_g",
    "total_exercise_calories_burned",
    "total_exercise_duration_minutes",
)

string_to_scores = {
    "bad": 1,
    "poor": 2,
    "average": 3,
    "good": 4,
    "great": 5,
}
    


def serialize_daily_log(daily_log):
    sleep_records = [serialize_sleep(sleep) for sleep in daily_log.sleep_records]
    meals = [serialize_meal(meal) for meal in daily_log.meals]
    exercises = [serialize_exercise(exercise) for exercise in daily_log.exercises]
    return {
        "date": daily_log.date.isoformat(),
        "mood": daily_log.mood if daily_log.mood is not None else "",
        "sleep_records": sleep_records,
        "total_sleep_minutes": sum(
            sleep["duration_minutes"] for sleep in sleep_records
        ),
        "meals": meals,
        "total_calories_consumed": sum(meal["total_calories"] for meal in meals),
        "total_protein_g": sum(meal["total_protein_g"] for meal in meals),
        "total_carbs_g": sum(meal["total_carbs_g"] for meal in meals),
        "total_fat_g": sum(meal["total_fat_g"] for meal in meals),
        "steps": daily_log.steps if daily_log.steps is not None else 0,
        "water_liters": daily_log.water_liters if daily_log.water_liters is not None else 0,
        "note": daily_log.note if daily_log.note is not None else "",
        "exercises": exercises,
        "total_exercise_calories_burned": sum(
            exercise["total_calories_burned"] for exercise in exercises
        ),
        "total_exercise_duration_minutes": sum(
            exercise["duration_minutes"] for exercise in exercises
        ),
    }


def serialize_sleep(sleep):
    return {
        "id": sleep.id,
        "sleep_type": sleep.sleep_type,
        "start_time": sleep.start_time.strftime("%H:%M"),
        "duration_minutes": int(
            (sleep.end_time - sleep.start_time).total_seconds() // 60
        ),
        "sleep_quality": sleep.sleep_quality,
    }


def serialize_meal(meal):
    return {
        "id": meal.id,
        "day_date": meal.day_date.isoformat(),
        "meal_type": meal.meal_type,
        "food_items": [serialize_food(food) for food in meal.food_items],
        "total_calories": sum(food.calories for food in meal.food_items),
        "total_protein_g": sum(food.protein_g for food in meal.food_items),
        "total_carbs_g": sum(food.carbs_g for food in meal.food_items),
        "total_fat_g": sum(food.fat_g for food in meal.food_items),
    }


def serialize_food(food):
    return {
        "id": food.id,
        "name": food.name,
        "calories": food.calories,
        "protein_g": food.protein_g,
        "carbs_g": food.carbs_g,
        "fat_g": food.fat_g,
    }


def serialize_exercise(exercise):
    move_durations = dict(
        db.session.query(
            table_exercise_move.c.exercise_move_id,
            table_exercise_move.c.duration_minutes,
        )
        .filter(table_exercise_move.c.exercise_id == exercise.id)
        .all()
    )
    exercise_moves = [
        {
            **serialize_exercise_move(exercise_move),
            "duration_minutes": move_durations.get(exercise_move.id, 0),
        }
        for exercise_move in exercise.exercise_moves
    ]
    return {
        "id": exercise.id,
        "day_date": exercise.day_date.isoformat(),
        "start_time": exercise.start_time.strftime("%H:%M"),
        "exercise_moves": exercise_moves,
        "duration_minutes": sum(move_durations.values()),
        "total_calories_burned": sum(
            exercise_move["calories_burned_per_minute"] * exercise_move["duration_minutes"]
            for exercise_move in exercise_moves
        ),
    }

def average(values):
    return round(sum(values) / len(values), 2) if values else None

def report_suffix(key):
    return key.removeprefix("total_") if key.startswith("total_") else key

def serialize_exercise_move(exercise_move):
    return {
        "id": exercise_move.id,
        "name": exercise_move.name,
        "body_focus": exercise_move.body_focus,
        "calories_burned_per_minute": exercise_move.calories_burned_per_minute,
    }


def parse_date(value):
    if not isinstance(value, str):
        raise TypeError("Date must use YYYY-MM-DD format.")
    return date.fromisoformat(value)


def parse_datetime(value):
    if not isinstance(value, str):
        raise TypeError("Date and time must use ISO format.")
    return datetime.fromisoformat(value)


def parse_sleep_start_time(value, log_date):
    if not isinstance(value, str):
        raise TypeError("Sleep start time must use HH:MM format.")
    return datetime.combine(log_date, time.fromisoformat(value))


def parse_sleep_duration(value):
    duration_minutes = int(value)
    if duration_minutes <= 0:
        raise TypeError("Sleep duration must be greater than zero.")
    return duration_minutes


def parse_exercise_start_time(value, log_date):
    if not isinstance(value, str):
        raise TypeError("Exercise start time must use HH:MM format.")
    if "T" in value or " " in value:
        start_time = parse_datetime(value)
        if start_time.date() != log_date:
            raise TypeError("Exercise start time must be on the daily log date.")
        return start_time
    return datetime.combine(log_date, time.fromisoformat(value))


def get_json_data():
    return request.get_json(silent=True) or {}


@api_blueprint.route("/api/daily_logs", methods=["GET"])
def get_daily_logs():
    try:
        start_date = (
            date.fromisoformat(request.args["start_date"])
            if request.args.get("start_date")
            else None
        )
        end_date = (
            date.fromisoformat(request.args["end_date"])
            if request.args.get("end_date")
            else None
        )
        min_steps = (
            int(request.args["min_steps"])
            if request.args.get("min_steps")
            else None
        )
        max_steps = (
            int(request.args["max_steps"])
            if request.args.get("max_steps")
            else None
        )
        min_water = (
            float(request.args["min_water"])
            if request.args.get("min_water")
            else None
        )
        max_water = (
            float(request.args["max_water"])
            if request.args.get("max_water")
            else None
        )
        min_sleep_duration = (
            int(request.args["min_sleep_duration"])
            if request.args.get("min_sleep_duration")
            else None
        )
        max_sleep_duration = (
            int(request.args["max_sleep_duration"])
            if request.args.get("max_sleep_duration")
            else None
        )
        min_exercise_duration = (
            int(request.args["min_exercise_duration"])
            if request.args.get("min_exercise_duration")
            else None
        )
        max_exercise_duration = (
            int(request.args["max_exercise_duration"])
            if request.args.get("max_exercise_duration")
            else None
        )
    except TypeError:
        return {"error": "Invalid filter value."}, 400
    mood = request.args.get("mood")

    if start_date and end_date and start_date > end_date:
        return {"error": "Start date must be on or before end date."}, 400
    if mood and mood not in MOOD_OPTIONS:
        return {"error": "Invalid mood filter."}, 400
    if min_steps is not None and min_steps < 0:
        return {"error": "Minimum steps cannot be negative."}, 400
    if max_steps is not None and max_steps < 0:
        return {"error": "Maximum steps cannot be negative."}, 400
    if min_water is not None and (not isfinite(min_water) or min_water < 0):
        return {"error": "Minimum water intake must be a non-negative number."}, 400
    if max_water is not None and (not isfinite(max_water) or max_water < 0):
        return {"error": "Maximum water intake must be a non-negative number."}, 400
    if min_sleep_duration is not None and min_sleep_duration < 0:
        return {"error": "Minimum sleep duration cannot be negative."}, 400
    if max_sleep_duration is not None and max_sleep_duration < 0:
        return {"error": "Maximum sleep duration cannot be negative."}, 400
    if min_exercise_duration is not None and min_exercise_duration < 0:
        return {"error": "Minimum exercise duration cannot be negative."}, 400
    if max_exercise_duration is not None and max_exercise_duration < 0:
        return {"error": "Maximum exercise duration cannot be negative."}, 400
    if min_steps is not None and max_steps is not None and min_steps > max_steps:
        return {"error": "Minimum steps cannot exceed maximum steps."}, 400
    if min_water is not None and max_water is not None and min_water > max_water:
        return {"error": "Minimum water intake cannot exceed maximum water intake."}, 400
    if (
        min_sleep_duration is not None
        and max_sleep_duration is not None
        and min_sleep_duration > max_sleep_duration
    ):
        return {"error": "Minimum sleep duration cannot exceed maximum sleep duration."}, 400
    if (
        min_exercise_duration is not None
        and max_exercise_duration is not None
        and min_exercise_duration > max_exercise_duration
    ):
        return {
            "error": "Minimum exercise duration cannot exceed maximum exercise duration."
        }, 400

    sort_order = request.args.get("sort", "date_desc")
    if sort_order not in ("date_asc", "date_desc"):
        return {"error": "Invalid sort order."}, 400

    logs_query = DailyLog.query
    if start_date: logs_query = logs_query.filter(DailyLog.date >= start_date)
    if end_date: logs_query = logs_query.filter(DailyLog.date <= end_date)
    if min_steps: logs_query = logs_query.filter(DailyLog.steps >= min_steps)
    if max_steps: logs_query = logs_query.filter(DailyLog.steps <= max_steps)
    if min_water: logs_query = logs_query.filter(DailyLog.water_liters >= min_water)
    if max_water: logs_query = logs_query.filter(DailyLog.water_liters <= max_water)

    daily_logs = logs_query.order_by(DailyLog.date.asc() if sort_order == "date_asc" else DailyLog.date.desc()).all()
    serialized_logs = [serialize_daily_log(log) for log in daily_logs]

    if mood:
        serialized_logs = [log for log in serialized_logs if log["mood"] == mood]
    if min_sleep_duration:
        serialized_logs = [
            log for log in serialized_logs
            if log["total_sleep_minutes"] >= min_sleep_duration
        ]
    if max_sleep_duration:
        serialized_logs = [
            log for log in serialized_logs
            if log["total_sleep_minutes"] <= max_sleep_duration
        ]
    if min_exercise_duration:
        serialized_logs = [
            log for log in serialized_logs
            if log["total_exercise_duration_minutes"] >= min_exercise_duration
        ]
    if max_exercise_duration:
        serialized_logs = [
            log for log in serialized_logs
            if log["total_exercise_duration_minutes"] <= max_exercise_duration
        ]

    report = {
        f"average_{report_suffix(key)}": average([log[key] for log in serialized_logs])
        for key in measured_totals
    }
    report["average_mood"] = average(
        [
            string_to_scores[log["mood"]]
            for log in serialized_logs
            if log["mood"] in string_to_scores
        ]
    )
    sleep_quality_values = [
        string_to_scores[sleep["sleep_quality"]]
        for log in serialized_logs
        for sleep in log["sleep_records"]
        if sleep["sleep_quality"] in string_to_scores
    ]
    report["average_sleep_quality"] = average(sleep_quality_values)
    report.update(
        {
            f"total_{report_suffix(key)}": sum(log[key] for log in serialized_logs)
            for key in measured_totals
        }
    )

    return {
        "daily_logs": serialized_logs,
        "today_exists": db.session.get(DailyLog, date.today()) is not None,
        "report": report,
    }


@api_blueprint.route("/api/daily_logs", methods=["POST"])
def create_daily_log():
    data = get_json_data()
    try:
        log_date = parse_date(data.get("date", date.today().isoformat()))
        steps = int(data.get("steps", 0))
        water_liters = float(data.get("water_liters", 0))
    except (TypeError, ValueError):
        return {"error": "Invalid daily log values."}, 400
    if steps < 0 or not isfinite(water_liters) or water_liters < 0:
        return {"error": "Steps and water intake must be non-negative."}, 400
    if db.session.get(DailyLog, log_date) is not None:
        return {"error": "A daily log already exists for this date."}, 409
    if data.get("mood") not in MOOD_OPTIONS and data.get("mood") is not None:
        return {"error": "Invalid mood value."}, 400

    new_log = DailyLog(
        date=log_date,
        mood=data.get("mood"),
        steps=steps,
        water_liters=water_liters,
        note=data.get("note"),
    )
    db.session.add(new_log)
    db.session.commit()
    return {"daily_log": serialize_daily_log(new_log)}, 201


@api_blueprint.route("/api/daily_logs/today", methods=["GET"])
def get_today_status():
    return {"exists": db.session.get(DailyLog, date.today()) is not None}, 200


@api_blueprint.route("/api/daily_logs/<date_string>", methods=["GET"])
def get_daily_log(date_string):
    try:
        date_obj = date.fromisoformat(date_string)
    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD."}, 400

    daily_log = DailyLog.query.get(date_obj)
    if daily_log is None:
        return {"error": "Daily log not found."}, 404

    return serialize_daily_log(daily_log), 200


@api_blueprint.route("/api/daily_logs/<date_string>", methods=["DELETE"])
def delete_daily_log(date_string):
    try:
        date_obj = date.fromisoformat(date_string)
    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD."}, 400

    daily_log = DailyLog.query.get(date_obj)
    if daily_log is None:
        return {"error": "Daily log not found."}, 404

    db.session.delete(daily_log)
    db.session.commit()
    return {"status": "Success"}, 200


@api_blueprint.route("/api/daily_logs/<date_string>", methods=["PUT"])
def update_daily_log(date_string):
    try:
        date_obj = date.fromisoformat(date_string)
    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD."}, 400

    daily_log = DailyLog.query.get(date_obj)
    if daily_log is None:
        return {"error": "Daily log not found."}, 404

    data = get_json_data()
    try:
        steps = int(data.get("steps", daily_log.steps))
        water_liters = float(data.get("water_liters", daily_log.water_liters))
    except (TypeError, ValueError):
        return {"error": "Invalid daily log values."}, 400
    if steps < 0 or not isfinite(water_liters) or water_liters < 0:
        return {"error": "Steps and water intake must be non-negative."}, 400
    daily_log.mood = data.get("mood", daily_log.mood)
    daily_log.steps = steps
    daily_log.water_liters = water_liters
    daily_log.note = data.get("note", daily_log.note)

    db.session.commit()
    return {"status": "Success"}, 200


@api_blueprint.route("/api/sleep_records", methods=["GET"])
def get_sleep_records():
    sleep_records = Sleep.query.all()
    return {"sleep_records": [serialize_sleep(sleep) for sleep in sleep_records]}


@api_blueprint.route("/api/sleep_records", methods=["POST"])
def create_sleep_record():
    data = get_json_data()
    try:
        day_date = parse_date(data.get("day_date"))
        if "duration_minutes" in data:
            start_time = parse_sleep_start_time(data.get("start_time"), day_date)
            end_time = start_time + timedelta(
                minutes=parse_sleep_duration(data["duration_minutes"])
            )
        else:
            start_time = parse_datetime(data.get("start_time"))
            end_time = parse_datetime(data.get("end_time"))
    except (KeyError, TypeError, ValueError) as error:
        if str(error).startswith("Sleep "):
            return {"error": str(error)}, 400
        return {"error": "Invalid sleep record date or time."}, 400
    if data.get("sleep_type") not in SLEEP_TYPES:
        return {"error": "Invalid sleep type."}, 400
    if data.get("sleep_quality") not in SLEEP_QUALITIES:
        return {"error": "Invalid sleep quality."}, 400
    if start_time >= end_time:
        return {"error": "Sleep end time must be after start time."}, 400
    if db.session.get(DailyLog, day_date) is None:
        return {"error": "Daily log not found."}, 404

    new_sleep = Sleep(
        sleep_type=data.get("sleep_type"),
        day_date=day_date,
        start_time=start_time,
        end_time=end_time,
        sleep_quality=data.get("sleep_quality"),
    )
    db.session.add(new_sleep)
    db.session.commit()
    return {"sleep_record": serialize_sleep(new_sleep)}, 201


@api_blueprint.route("/api/sleep_records/<int:sleep_id>", methods=["DELETE"])
def delete_sleep_record(sleep_id):
    sleep_record = Sleep.query.filter_by(id=sleep_id).first()
    if sleep_record is None:
        return {"error": "Sleep record not found."}, 404

    db.session.delete(sleep_record)
    db.session.commit()
    return {"status": "Success"}, 200


@api_blueprint.route("/api/sleep_records/<int:sleep_id>", methods=["PUT"])
def update_sleep_record(sleep_id):
    sleep_record = Sleep.query.filter_by(id=sleep_id).first()
    if sleep_record is None:
        return {"error": "Sleep record not found."}, 404

    data = get_json_data()
    try:
        day_date = (
            parse_date(data["day_date"])
            if "day_date" in data
            else sleep_record.day_date
        )
        if "duration_minutes" in data or (
            "start_time" in data
            and "end_time" not in data
            and "T" not in data["start_time"]
            and " " not in data["start_time"]
        ):
            start_time = parse_sleep_start_time(
                data.get("start_time", sleep_record.start_time.strftime("%H:%M")),
                day_date,
            )
            duration_minutes = parse_sleep_duration(
                data.get(
                    "duration_minutes",
                    int(
                        (sleep_record.end_time - sleep_record.start_time)
                        .total_seconds()
                        // 60
                    ),
                )
            )
            end_time = start_time + timedelta(minutes=duration_minutes)
        else:
            start_time = (
                parse_datetime(data["start_time"])
                if "start_time" in data
                else sleep_record.start_time
            )
            end_time = (
                parse_datetime(data["end_time"])
                if "end_time" in data
                else sleep_record.end_time
            )
    except (TypeError, ValueError) as error:
        if str(error).startswith("Sleep "):
            return {"error": str(error)}, 400
        return {"error": "Invalid sleep record date or time."}, 400
    sleep_type = data.get("sleep_type", sleep_record.sleep_type)
    sleep_quality = data.get("sleep_quality", sleep_record.sleep_quality)
    if sleep_type not in SLEEP_TYPES:
        return {"error": "Invalid sleep type."}, 400
    if sleep_quality not in SLEEP_QUALITIES:
        return {"error": "Invalid sleep quality."}, 400
    if start_time >= end_time:
        return {"error": "Sleep end time must be after start time."}, 400
    if db.session.get(DailyLog, day_date) is None:
        return {"error": "Daily log not found."}, 404

    sleep_record.sleep_type = sleep_type
    sleep_record.start_time = start_time
    sleep_record.end_time = end_time
    sleep_record.day_date = day_date
    sleep_record.sleep_quality = sleep_quality

    db.session.commit()
    return {"status": "Success"}, 200


@api_blueprint.route("/api/meals", methods=["GET"])
def get_meals():
    meals = Meal.query.all()
    return {"meals": [serialize_meal(meal) for meal in meals]}


@api_blueprint.route("/api/meals", methods=["POST"])
def create_meal():
    data = get_json_data()
    try:
        day_date = parse_date(data.get("day_date"))
    except (TypeError, ValueError):
        return {"error": "Invalid meal date."}, 400
    if data.get("meal_type") not in MEAL_TYPES:
        return {"error": "Invalid meal type."}, 400
    if db.session.get(DailyLog, day_date) is None:
        return {"error": "Daily log not found."}, 404
    if data["meal_type"] != "snack" and Meal.query.filter_by(
        day_date=day_date, meal_type=data["meal_type"]
    ).first():
        return {"error": f"A {data['meal_type']} meal already exists for this day."}, 409

    new_meal = Meal(
        meal_type=data.get("meal_type"),
        day_date=day_date,
    )
    db.session.add(new_meal)
    db.session.commit()
    return {"meal": serialize_meal(new_meal)}, 201


@api_blueprint.route("/api/meals/<int:meal_id>", methods=["DELETE"])
def delete_meal(meal_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return {"error": "Meal not found."}, 404

    db.session.delete(meal)
    db.session.commit()
    return {"status": "Success"}, 200


@api_blueprint.route("/api/meals/<int:meal_id>", methods=["PUT"])
def update_meal(meal_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return {"error": "Meal not found."}, 404

    data = get_json_data()
    meal_type = data.get("meal_type", meal.meal_type)
    try:
        day_date = parse_date(data.get("day_date", meal.day_date.isoformat()))
    except (TypeError, ValueError):
        return {"error": "Invalid meal date."}, 400
    if meal_type not in MEAL_TYPES:
        return {"error": "Invalid meal type."}, 400
    if db.session.get(DailyLog, day_date) is None:
        return {"error": "Daily log not found."}, 404
    if meal_type != "snack" and Meal.query.filter(
        Meal.day_date == day_date,
        Meal.meal_type == meal_type,
        Meal.id != meal.id,
    ).first():
        return {"error": f"A {meal_type} meal already exists for this day."}, 409
    meal.meal_type = meal_type
    meal.day_date = day_date

    db.session.commit()
    return {"status": "Success"}, 200


@api_blueprint.route("/api/meals/<int:meal_id>/food", methods=["POST"])
@api_blueprint.route("/api/meals/<int:meal_id>/", methods=["POST"])
def add_food_to_meal(meal_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return {"error": "Meal not found."}, 404

    data = get_json_data()
    food_id = data.get("food_id")
    food_item = db.session.get(Food, food_id)
    if food_item is None:
        return {"error": "Food item not found."}, 404

    if food_item not in meal.food_items:
        meal.food_items.append(food_item)
    db.session.commit()
    return {"status": "Success"}, 201


@api_blueprint.route("/api/meals/<int:meal_id>/food/<int:food_id>", methods=["DELETE"])
def remove_food_from_meal(meal_id, food_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return {"error": "Meal not found."}, 404

    food_item = db.session.get(Food, food_id)
    if food_item is None:
        return {"error": "Food item not found."}, 404

    if food_item in meal.food_items:
        meal.food_items.remove(food_item)
        db.session.commit()
        return {"status": "Success"}, 200
    else:
        return {"error": "Food item not associated with this meal."}, 404


@api_blueprint.route("/api/foods", methods=["GET"])
def get_foods():
    foods_query = Food.query
    search_value = request.args.get("q")
    if search_value is not None and not search_value.strip():
        return {"foods": []}
    search_terms = search_value.strip().casefold().split() if search_value else []
    for term in search_terms:
        foods_query = foods_query.filter(
            func.lower(Food.name).contains(term, autoescape=True)
        )
    foods = foods_query.order_by(Food.name).all()
    return {"foods": [serialize_food(food) for food in foods]}


@api_blueprint.route("/api/foods", methods=["POST"])
def create_food():
    data = get_json_data()
    try:
        food_values = {
            field: int(data.get(field))
            for field in ("calories", "protein_g", "carbs_g", "fat_g")
        }
    except (TypeError, ValueError):
        return {"error": "Nutrition values must be whole numbers."}, 400
    name = data.get("name")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 120:
        return {"error": "Food name must be between 1 and 120 characters."}, 400
    if any(value < 0 for value in food_values.values()):
        return {"error": "Nutrition values cannot be negative."}, 400

    food = Food(name=name.strip(), **food_values)
    db.session.add(food)
    db.session.commit()
    return {"food": serialize_food(food)}, 201


@api_blueprint.route("/api/foods/<int:food_id>", methods=["PUT"])
def update_food(food_id):
    food = db.session.get(Food, food_id)
    if food is None:
        return {"error": "Food item not found."}, 404

    data = get_json_data()
    name = data.get("name", food.name)
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 120:
        return {"error": "Food name must be between 1 and 120 characters."}, 400
    try:
        food_values = {
            field: int(data.get(field, getattr(food, field)))
            for field in ("calories", "protein_g", "carbs_g", "fat_g")
        }
    except (TypeError, ValueError):
        return {"error": "Nutrition values must be whole numbers."}, 400
    if any(value < 0 for value in food_values.values()):
        return {"error": "Nutrition values cannot be negative."}, 400

    food.name = name.strip()
    for field, value in food_values.items():
        setattr(food, field, value)
    db.session.commit()
    return {"food": serialize_food(food)}, 200


@api_blueprint.route("/api/foods/<int:food_id>", methods=["DELETE"])
def delete_food(food_id):
    food = db.session.get(Food, food_id)
    if food is None:
        return {"error": "Food item not found."}, 404

    for meal in list(food.meals):
        meal.food_items.remove(food)
    db.session.delete(food)
    db.session.commit()
    return {"status": "Success"}, 200


def validate_exercise_move_ids(move_ids):
    if not isinstance(move_ids, list):
        raise TypeError("Exercise move IDs must be a list.")
    try:
        normalized_ids = {int(move_id) for move_id in move_ids}
    except (TypeError, ValueError):
        raise TypeError("Exercise move IDs must be integers.") from None
    exercise_moves = Exercise_Move.query.filter(
        Exercise_Move.id.in_(normalized_ids)
    ).all()
    if len(exercise_moves) != len(normalized_ids):
        raise ValueError("One or more exercise moves were not found.")
    return exercise_moves


def parse_exercise_move_durations(data, existing_exercise=None):
    if "exercise_moves" in data:
        move_entries = data["exercise_moves"]
        if not isinstance(move_entries, list):
            raise ValueError("Exercise moves must be a list.")
        try:
            move_ids = [int(entry["id"]) for entry in move_entries]
            durations = [int(entry["duration_minutes"]) for entry in move_entries]
        except (KeyError, TypeError, ValueError):
            raise ValueError("Each exercise move needs an ID and duration.") from None
        if len(set(move_ids)) != len(move_ids):
            raise ValueError("Exercise moves cannot be repeated.")
        if any(duration <= 0 for duration in durations):
            raise ValueError("Each exercise move duration must be greater than zero.")
        moves_by_id = {
            move.id: move for move in validate_exercise_move_ids(move_ids)
        }
        return [
            (moves_by_id[move_id], duration)
            for move_id, duration in zip(move_ids, durations)
        ]

    if "move_ids" in data or "duration_minutes" in data:
        moves = validate_exercise_move_ids(data.get("move_ids", []))
        if not moves:
            return []
        try:
            duration = int(data["duration_minutes"])
        except (KeyError, TypeError, ValueError):
            raise ValueError("Exercise duration must be a whole number.") from None
        if duration <= 0:
            raise ValueError("Exercise duration must be greater than zero.")
        return [(move, duration) for move in moves]

    if existing_exercise is None:
        return []

    existing_durations = dict(
        db.session.query(
            table_exercise_move.c.exercise_move_id,
            table_exercise_move.c.duration_minutes,
        )
        .filter(table_exercise_move.c.exercise_id == existing_exercise.id)
        .all()
    )
    return [
        (move, existing_durations[move.id])
        for move in existing_exercise.exercise_moves
        if move.id in existing_durations
    ]


@api_blueprint.route("/api/exercises", methods=["POST"])
def create_exercise():
    data = get_json_data()
    try:
        day_date = parse_date(data.get("day_date"))
        start_time = parse_exercise_start_time(data.get("start_time"), day_date)
        exercise_moves = parse_exercise_move_durations(data)
    except (TypeError, ValueError) as error:
        return {"error": str(error) or "Invalid exercise values."}, 400
    if db.session.get(DailyLog, day_date) is None:
        return {"error": "Daily log not found."}, 404

    exercise = Exercise(
        day_date=day_date,
        start_time=start_time,
    )
    db.session.add(exercise)
    db.session.flush()
    if exercise_moves:
        db.session.execute(
            table_exercise_move.insert(),
            [
                {
                    "exercise_id": exercise.id,
                    "exercise_move_id": exercise_move.id,
                    "duration_minutes": duration,
                }
                for exercise_move, duration in exercise_moves
            ],
        )
    db.session.commit()
    return {"exercise": serialize_exercise(exercise)}, 201


@api_blueprint.route("/api/exercises/<int:exercise_id>", methods=["PUT"])
def update_exercise(exercise_id):
    exercise = db.session.get(Exercise, exercise_id)
    if exercise is None:
        return {"error": "Exercise not found."}, 404

    data = get_json_data()
    try:
        day_date = parse_date(data.get("day_date", exercise.day_date.isoformat()))
        start_time = parse_exercise_start_time(
            data.get("start_time", exercise.start_time.strftime("%H:%M")),
            day_date,
        )
        exercise_moves = parse_exercise_move_durations(data, exercise)
    except (TypeError, ValueError) as error:
        return {"error": str(error) or "Invalid exercise values."}, 400
    if db.session.get(DailyLog, day_date) is None:
        return {"error": "Daily log not found."}, 404

    exercise.day_date = day_date
    exercise.start_time = start_time
    db.session.execute(
        table_exercise_move.delete().where(
            table_exercise_move.c.exercise_id == exercise.id
        )
    )
    if exercise_moves:
        db.session.execute(
            table_exercise_move.insert(),
            [
                {
                    "exercise_id": exercise.id,
                    "exercise_move_id": exercise_move.id,
                    "duration_minutes": duration,
                }
                for exercise_move, duration in exercise_moves
            ],
        )
    db.session.expire(exercise, ["exercise_moves"])
    db.session.commit()
    return {"exercise": serialize_exercise(exercise)}, 200


@api_blueprint.route("/api/exercises/<int:exercise_id>", methods=["DELETE"])
def delete_exercise(exercise_id):
    exercise = db.session.get(Exercise, exercise_id)
    if exercise is None:
        return {"error": "Exercise not found."}, 404

    exercise.exercise_moves.clear()
    db.session.delete(exercise)
    db.session.commit()
    return {"status": "Success"}, 200


@api_blueprint.route("/api/exercise_moves", methods=["GET"])
def get_exercise_moves():
    exercise_moves_query = Exercise_Move.query
    search_value = request.args.get("q")
    search_terms = search_value.strip().casefold().split() if search_value else []
    body_focus = request.args.get("body_focus", "").strip()
    if body_focus and body_focus not in BODY_FOCUS_AREAS:
        return {"error": "Invalid exercise body focus."}, 400
    if search_value is not None and not search_value.strip() and not body_focus:
        return {"exercise_moves": []}
    for term in search_terms:
        exercise_moves_query = exercise_moves_query.filter(
            func.lower(Exercise_Move.name).contains(term, autoescape=True)
        )
    if body_focus:
        exercise_moves_query = exercise_moves_query.filter(
            Exercise_Move.body_focus == body_focus
        )
    exercise_moves = exercise_moves_query.order_by(Exercise_Move.name).all()
    return {"exercise_moves": [serialize_exercise_move(move) for move in exercise_moves]}


@api_blueprint.route("/api/exercise_moves", methods=["POST"])
def create_exercise_move():
    data = get_json_data()
    try:
        calories_burned_per_minute = int(data.get("calories_burned_per_minute"))
    except (TypeError, ValueError):
        return {"error": "Calories burned per minute must be a whole number."}, 400
    name = data.get("name", "")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 120:
        return {"error": "Exercise move name must be between 1 and 120 characters."}, 400
    body_focus = data.get("body_focus")
    if body_focus not in BODY_FOCUS_AREAS:
        return {"error": "Invalid exercise body focus."}, 400
    if calories_burned_per_minute < 0:
        return {"error": "Calories burned per minute cannot be negative."}, 400

    exercise_move = Exercise_Move(
        name=name.strip(),
        body_focus=body_focus,
        calories_burned_per_minute=calories_burned_per_minute,
    )
    db.session.add(exercise_move)
    db.session.commit()
    return {"exercise_move": serialize_exercise_move(exercise_move)}, 201


@api_blueprint.route("/api/exercise_moves/<int:exercise_move_id>", methods=["PUT"])
def update_exercise_move(exercise_move_id):
    exercise_move = db.session.get(Exercise_Move, exercise_move_id)
    if exercise_move is None:
        return {"error": "Exercise move not found."}, 404

    data = get_json_data()
    name = data.get("name", exercise_move.name)
    body_focus = data.get("body_focus", exercise_move.body_focus)
    try:
        calories_burned_per_minute = int(
            data.get(
                "calories_burned_per_minute",
                exercise_move.calories_burned_per_minute,
            )
        )
    except (TypeError, ValueError):
        return {"error": "Calories burned per minute must be a whole number."}, 400
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 120:
        return {"error": "Exercise move name must be between 1 and 120 characters."}, 400
    if body_focus not in BODY_FOCUS_AREAS:
        return {"error": "Invalid exercise body focus."}, 400
    if calories_burned_per_minute < 0:
        return {"error": "Calories burned per minute cannot be negative."}, 400

    exercise_move.name = name.strip()
    exercise_move.body_focus = body_focus
    exercise_move.calories_burned_per_minute = calories_burned_per_minute
    db.session.commit()
    return {"exercise_move": serialize_exercise_move(exercise_move)}, 200


@api_blueprint.route("/api/exercise_moves/<int:exercise_move_id>", methods=["DELETE"])
def delete_exercise_move(exercise_move_id):
    exercise_move = db.session.get(Exercise_Move, exercise_move_id)
    if exercise_move is None:
        return {"error": "Exercise move not found."}, 404

    exercise_move.exercises.clear()
    db.session.delete(exercise_move)
    db.session.commit()
    return {"status": "Success"}, 200


@api_blueprint.route("/")
def check():
    return "Flask is working"
