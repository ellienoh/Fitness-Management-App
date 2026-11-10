
from datetime import date, datetime, time
from math import isfinite

from flask import Flask, request
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import case, func

app = Flask(__name__)  # flask app

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///site.db"  # database path
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False  # disable warnings

db = SQLAlchemy(app)  # sql database
migrate = Migrate(app, db)  # database migration tool

SLEEP_TYPES = ["nap", "night"]
SLEEP_QUALITIES = ["poor", "fair", "good", "excellent"]
MEAL_TYPES = ["breakfast", "lunch", "dinner", "snack"]
BODY_FOCUS_AREAS = ["upper body", "lower body", "core", "full body", "cardio"]


class DailyLog(db.Model):
    date = db.Column(db.Date, primary_key=True)
    mood = db.Column(db.String(20), nullable=True)
    sleep_records = db.relationship(
        "Sleep",
        back_populates="daily_log",
        cascade="all, delete-orphan",
        order_by="Sleep.start_time",
    )
    meals = db.relationship(
        "Meal", back_populates="daily_log", cascade="all, delete-orphan"
    )
    steps = db.Column(db.Integer, default=0)
    water_liters = db.Column(db.Float, default=0)
    note = db.Column(db.String(2000), nullable=True)
    exercises = db.relationship(
        "Exercise",
        back_populates="daily_log",
        cascade="all, delete-orphan",
        order_by="Exercise.duration_minutes",
    )


class Meal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    daily_log = db.relationship("DailyLog", back_populates="meals")
    day_date = db.Column(db.Date, db.ForeignKey("daily_log.date"), nullable=False)
    meal_type = db.Column(db.String(12), nullable=False)
    food_items = db.relationship(
        "Food", secondary="meal_food", backref="meals"
    )


class Food(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    calories = db.Column(db.Integer, nullable=False)
    protein_g = db.Column(db.Integer, nullable=False)
    carbs_g = db.Column(db.Integer, nullable=False)
    fat_g = db.Column(db.Integer, nullable=False)


class Sleep(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sleep_type = db.Column(db.String(12), nullable=False)
    daily_log = db.relationship("DailyLog", back_populates="sleep_records")
    day_date = db.Column(db.Date, db.ForeignKey("daily_log.date"), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    sleep_quality = db.Column(db.String(20), nullable=False)


class Exercise(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    duration_minutes = db.Column(db.Integer, nullable=False)
    daily_log = db.relationship("DailyLog", back_populates="exercises")
    day_date = db.Column(db.Date, db.ForeignKey("daily_log.date"), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    exercise_moves = db.relationship(
        "Exercise_Move", secondary="exercise_move_assignment", back_populates="exercises"
    )


class Exercise_Move(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    body_focus = db.Column(db.String(120), nullable=False)
    calories_burned_per_minute = db.Column(db.Integer, nullable=False)
    exercises = db.relationship(
        "Exercise", secondary="exercise_move_assignment", back_populates="exercise_moves"
    )


table_meal_food = db.Table(
    "meal_food",
    db.Column("meal_id", db.Integer, db.ForeignKey("meal.id"), primary_key=True),
    db.Column("food_id", db.Integer, db.ForeignKey("food.id"), primary_key=True),
)

table_exercise_move = db.Table(
    "exercise_move_assignment",
    db.Column("exercise_id", db.Integer, db.ForeignKey("exercise.id"), primary_key=True),
    db.Column(
        "exercise_move_id",
        db.Integer,
        db.ForeignKey("exercise__move.id"),
        primary_key=True,
    ),
)


def serialize_daily_log(daily_log):
    return {
        "date": daily_log.date.isoformat(),
        "mood": daily_log.mood if daily_log.mood is not None else "",
        "sleep_records": [serialize_sleep(sleep) for sleep in daily_log.sleep_records],
        "meals": [serialize_meal(meal) for meal in daily_log.meals],
        "steps": daily_log.steps if daily_log.steps is not None else 0,
        "water_liters": daily_log.water_liters if daily_log.water_liters is not None else 0,
        "note": daily_log.note if daily_log.note is not None else "",
        "exercises": [serialize_exercise(exercise) for exercise in daily_log.exercises],
    }


def serialize_sleep(sleep):
    return {
        "id": sleep.id,
        "day_date": sleep.day_date.isoformat(),
        "sleep_type": sleep.sleep_type,
        "start_time": sleep.start_time.isoformat(),
        "end_time": sleep.end_time.isoformat(),
        "sleep_quality": sleep.sleep_quality,
    }


def serialize_meal(meal):
    return {
        "id": meal.id,
        "day_date": meal.day_date.isoformat(),
        "meal_type": meal.meal_type,
        "food_items": [serialize_food(food) for food in meal.food_items],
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
    return {
        "id": exercise.id,
        "day_date": exercise.day_date.isoformat(),
        "duration_minutes": exercise.duration_minutes,
        "start_time": exercise.start_time.strftime("%H:%M"),
        "exercise_moves": [
            serialize_exercise_move(exercise_move)
            for exercise_move in exercise.exercise_moves
        ],
    }


def serialize_exercise_move(exercise_move):
    return {
        "id": exercise_move.id,
        "name": exercise_move.name,
        "body_focus": exercise_move.body_focus,
        "calories_burned_per_minute": exercise_move.calories_burned_per_minute,
    }


def parse_date(value):
    if not isinstance(value, str):
        raise ValueError("Date must use YYYY-MM-DD format.")
    return date.fromisoformat(value)


def parse_datetime(value):
    if not isinstance(value, str):
        raise ValueError("Date and time must use ISO format.")
    return datetime.fromisoformat(value)


def parse_exercise_start_time(value, log_date):
    if not isinstance(value, str):
        raise ValueError("Exercise start time must use HH:MM format.")
    if "T" in value or " " in value:
        start_time = parse_datetime(value)
        if start_time.date() != log_date:
            raise ValueError("Exercise start time must be on the daily log date.")
        return start_time
    return datetime.combine(log_date, time.fromisoformat(value))


def get_json_data():
    return request.get_json(silent=True) or {}


@app.route("/api/daily_logs", methods=["GET"])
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
    except ValueError:
        return {"error": "Invalid filter value."}, 400

    if start_date and end_date and start_date > end_date:
        return {"error": "Start date must be on or before end date."}, 400
    if min_steps is not None and min_steps < 0:
        return {"error": "Minimum steps cannot be negative."}, 400
    if max_steps is not None and max_steps < 0:
        return {"error": "Maximum steps cannot be negative."}, 400
    if min_water is not None and (not isfinite(min_water) or min_water < 0):
        return {"error": "Minimum water intake must be a non-negative number."}, 400
    if max_water is not None and (not isfinite(max_water) or max_water < 0):
        return {"error": "Maximum water intake must be a non-negative number."}, 400
    if min_steps is not None and max_steps is not None and min_steps > max_steps:
        return {"error": "Minimum steps cannot exceed maximum steps."}, 400
    if min_water is not None and max_water is not None and min_water > max_water:
        return {"error": "Minimum water intake cannot exceed maximum water intake."}, 400

    sort_order = request.args.get("sort", "date_desc")
    if sort_order not in ("date_asc", "date_desc"):
        return {"error": "Invalid sort order."}, 400

    logs_query = DailyLog.query
    if start_date:
        logs_query = logs_query.filter(DailyLog.date >= start_date)
    if end_date:
        logs_query = logs_query.filter(DailyLog.date <= end_date)
    if min_steps is not None:
        logs_query = logs_query.filter(DailyLog.steps >= min_steps)
    if max_steps is not None:
        logs_query = logs_query.filter(DailyLog.steps <= max_steps)
    if min_water is not None:
        logs_query = logs_query.filter(DailyLog.water_liters >= min_water)
    if max_water is not None:
        logs_query = logs_query.filter(DailyLog.water_liters <= max_water)

    mood_score = case(
        (DailyLog.mood == "bad", 1),
        (DailyLog.mood == "poor", 2),
        (DailyLog.mood == "average", 3),
        (DailyLog.mood == "good", 4),
        (DailyLog.mood == "great", 5),
        else_=None,
    )

    averages = logs_query.with_entities(
        func.avg(func.coalesce(DailyLog.steps, 0)),
        func.avg(func.coalesce(DailyLog.water_liters, 0)),
        func.avg(mood_score),
    ).one()
    daily_logs = logs_query.order_by(
        DailyLog.date.asc() if sort_order == "date_asc" else DailyLog.date.desc()
    ).all()

    return {
        "daily_logs": [serialize_daily_log(log) for log in daily_logs],
        "today_exists": db.session.get(DailyLog, date.today()) is not None,
        "report": {
            "average_steps": round(averages[0], 2) if averages[0] is not None else None,
            "average_water_liters": (
                round(averages[1], 2) if averages[1] is not None else None
            ),
            "average_mood": round(averages[2], 2) if averages[2] is not None else None,
        },
    }


@app.route("/api/daily_logs", methods=["POST"])
def create_daily_log():
    data = get_json_data()
    try:
        log_date = parse_date(data.get("date"))
        steps = int(data.get("steps", 0))
        water_liters = float(data.get("water_liters", 0))
    except (TypeError, ValueError):
        return {"error": "Invalid daily log values."}, 400
    if steps < 0 or not isfinite(water_liters) or water_liters < 0:
        return {"error": "Steps and water intake must be non-negative."}, 400
    if db.session.get(DailyLog, log_date) is not None:
        return {"error": "A daily log already exists for this date."}, 409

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


@app.route("/api/daily_logs/today", methods=["GET"])
def get_today_status():
    return {"exists": db.session.get(DailyLog, date.today()) is not None}, 200


@app.route("/api/daily_logs/<date_string>", methods=["GET"])
def get_daily_log(date_string):
    try:
        date_obj = date.fromisoformat(date_string)
    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD."}, 400

    daily_log = DailyLog.query.get(date_obj)
    if daily_log is None:
        return {"error": "Daily log not found."}, 404

    return serialize_daily_log(daily_log), 200


@app.route("/api/daily_logs/<date_string>", methods=["DELETE"])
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


@app.route("/api/daily_logs/<date_string>", methods=["PUT"])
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


@app.route("/api/sleep_records", methods=["GET"])
def get_sleep_records():
    sleep_records = Sleep.query.all()
    return {"sleep_records": [serialize_sleep(sleep) for sleep in sleep_records]}


@app.route("/api/sleep_records", methods=["POST"])
def create_sleep_record():
    data = get_json_data()
    try:
        day_date = parse_date(data.get("day_date"))
        start_time = parse_datetime(data.get("start_time"))
        end_time = parse_datetime(data.get("end_time"))
    except (TypeError, ValueError):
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


@app.route("/api/sleep_records/<int:sleep_id>", methods=["DELETE"])
def delete_sleep_record(sleep_id):
    sleep_record = Sleep.query.filter_by(id=sleep_id).first()
    if sleep_record is None:
        return {"error": "Sleep record not found."}, 404

    db.session.delete(sleep_record)
    db.session.commit()
    return {"status": "Success"}, 200


@app.route("/api/sleep_records/<int:sleep_id>", methods=["PUT"])
def update_sleep_record(sleep_id):
    sleep_record = Sleep.query.filter_by(id=sleep_id).first()
    if sleep_record is None:
        return {"error": "Sleep record not found."}, 404

    data = get_json_data()
    try:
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
        day_date = (
            parse_date(data["day_date"])
            if "day_date" in data
            else sleep_record.day_date
        )
    except (TypeError, ValueError):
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


@app.route("/api/meals", methods=["GET"])
def get_meals():
    meals = Meal.query.all()
    return {"meals": [serialize_meal(meal) for meal in meals]}


@app.route("/api/meals", methods=["POST"])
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


@app.route("/api/meals/<int:meal_id>", methods=["DELETE"])
def delete_meal(meal_id):
    meal = db.session.get(Meal, meal_id)
    if meal is None:
        return {"error": "Meal not found."}, 404

    db.session.delete(meal)
    db.session.commit()
    return {"status": "Success"}, 200


@app.route("/api/meals/<int:meal_id>", methods=["PUT"])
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


@app.route("/api/meals/<int:meal_id>/food", methods=["POST"])
@app.route("/api/meals/<int:meal_id>/", methods=["POST"])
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


@app.route("/api/meals/<int:meal_id>/food/<int:food_id>", methods=["DELETE"])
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


@app.route("/api/foods", methods=["GET"])
def get_foods():
    foods = Food.query.order_by(Food.name).all()
    return {"foods": [serialize_food(food) for food in foods]}


@app.route("/api/foods", methods=["POST"])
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


@app.route("/api/foods/<int:food_id>", methods=["PUT"])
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


@app.route("/api/foods/<int:food_id>", methods=["DELETE"])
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
        raise ValueError("Exercise move IDs must be a list.")
    try:
        normalized_ids = {int(move_id) for move_id in move_ids}
    except (TypeError, ValueError):
        raise ValueError("Exercise move IDs must be integers.") from None
    exercise_moves = Exercise_Move.query.filter(
        Exercise_Move.id.in_(normalized_ids)
    ).all()
    if len(exercise_moves) != len(normalized_ids):
        raise ValueError("One or more exercise moves were not found.")
    return exercise_moves


@app.route("/api/exercises", methods=["POST"])
def create_exercise():
    data = get_json_data()
    try:
        day_date = parse_date(data.get("day_date"))
        start_time = parse_exercise_start_time(data.get("start_time"), day_date)
        duration_minutes = int(data.get("duration_minutes"))
        exercise_moves = validate_exercise_move_ids(data.get("move_ids", []))
    except (TypeError, ValueError) as error:
        return {"error": str(error) or "Invalid exercise values."}, 400
    if duration_minutes <= 0:
        return {"error": "Exercise duration must be greater than zero."}, 400
    if db.session.get(DailyLog, day_date) is None:
        return {"error": "Daily log not found."}, 404

    exercise = Exercise(
        day_date=day_date,
        start_time=start_time,
        duration_minutes=duration_minutes,
        exercise_moves=exercise_moves,
    )
    db.session.add(exercise)
    db.session.commit()
    return {"exercise": serialize_exercise(exercise)}, 201


@app.route("/api/exercises/<int:exercise_id>", methods=["PUT"])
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
        duration_minutes = int(data.get("duration_minutes", exercise.duration_minutes))
        exercise_moves = (
            validate_exercise_move_ids(data["move_ids"])
            if "move_ids" in data
            else exercise.exercise_moves
        )
    except (TypeError, ValueError) as error:
        return {"error": str(error) or "Invalid exercise values."}, 400
    if duration_minutes <= 0:
        return {"error": "Exercise duration must be greater than zero."}, 400
    if db.session.get(DailyLog, day_date) is None:
        return {"error": "Daily log not found."}, 404

    exercise.day_date = day_date
    exercise.start_time = start_time
    exercise.duration_minutes = duration_minutes
    exercise.exercise_moves = exercise_moves
    db.session.commit()
    return {"exercise": serialize_exercise(exercise)}, 200


@app.route("/api/exercises/<int:exercise_id>", methods=["DELETE"])
def delete_exercise(exercise_id):
    exercise = db.session.get(Exercise, exercise_id)
    if exercise is None:
        return {"error": "Exercise not found."}, 404

    exercise.exercise_moves.clear()
    db.session.delete(exercise)
    db.session.commit()
    return {"status": "Success"}, 200


@app.route("/api/exercise_moves", methods=["GET"])
def get_exercise_moves():
    exercise_moves = Exercise_Move.query.order_by(Exercise_Move.name).all()
    return {"exercise_moves": [serialize_exercise_move(move) for move in exercise_moves]}


@app.route("/api/exercise_moves", methods=["POST"])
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


@app.route("/api/exercise_moves/<int:exercise_move_id>", methods=["PUT"])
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


@app.route("/api/exercise_moves/<int:exercise_move_id>", methods=["DELETE"])
def delete_exercise_move(exercise_move_id):
    exercise_move = db.session.get(Exercise_Move, exercise_move_id)
    if exercise_move is None:
        return {"error": "Exercise move not found."}, 404

    exercise_move.exercises.clear()
    db.session.delete(exercise_move)
    db.session.commit()
    return {"status": "Success"}, 200


@app.route("/")
def check():
    return "Flask is working"

if __name__ == "__main__":
    app.run(debug=True)
