
from datetime import date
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
    start_time = db.Column(db.DateTime, primary_key=True)
    end_time = db.Column(db.DateTime, nullable=False)
    sleep_quality = db.Column(db.String(20), nullable=False)


class Exercise(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    duration_minutes = db.Column(db.Integer, nullable=False)
    daily_log = db.relationship("DailyLog", back_populates="exercises")
    day_date = db.Column(db.Date, db.ForeignKey("daily_log.date"), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)


class Exercise_Move(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    body_focus = db.Column(db.String(120), nullable=False)
    calories_burned_per_minute = db.Column(db.Integer, nullable=False)


table_meal_food = db.Table(
    "meal_food",
    db.Column("meal_id", db.Integer, db.ForeignKey("meal.id"), primary_key=True),
    db.Column("food_id", db.Integer, db.ForeignKey("food.id"), primary_key=True),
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
        "sleep_type": sleep.sleep_type,
        "start_time": sleep.start_time.isoformat(),
        "end_time": sleep.end_time.isoformat(),
        "sleep_quality": sleep.sleep_quality,
    }


def serialize_meal(meal):
    return {
        "meal_type": meal.meal_type,
        "food_items": [serialize_food(food) for food in meal.food_items],
    }


def serialize_food(food):
    return {
        "name": food.name,
        "calories": food.calories,
        "protein_g": food.protein_g,
        "carbs_g": food.carbs_g,
        "fat_g": food.fat_g,
    }


def serialize_exercise(exercise):
    return {
        "duration_minutes": exercise.duration_minutes,
        "start_time": exercise.start_time.isoformat(),
    }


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
    data = request.get_json()
    new_log = DailyLog(
        date=date.fromisoformat(data.get("date")),
        mood=data.get("mood"),
        steps=data.get("steps"),
        water_liters=data.get("water_liters"),
        note=data.get("note"),
    )
    db.session.add(new_log)
    db.session.commit()
    return {"status": "Success"}, 201


@app.route("/api/daily_logs/<date>", methods=["GET"])
def get_daily_log(date_string):
    try:
        date_obj = date.fromisoformat(date_string)
    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD."}, 400

    daily_log = DailyLog.query.get(date_obj)
    if daily_log is None:
        return {"error": "Daily log not found."}, 404

    return serialize_daily_log(daily_log), 200


@app.route("/api/daily_logs/<date>", methods=["DELETE"])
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


@app.route("/api/daily_logs/<date>", methods=["PUT"])
def update_daily_log(date_string):
    try:
        date_obj = date.fromisoformat(date_string)
    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD."}, 400

    daily_log = DailyLog.query.get(date_obj)
    if daily_log is None:
        return {"error": "Daily log not found."}, 404

    data = request.get_json()
    daily_log.mood = data.get("mood", daily_log.mood)
    daily_log.steps = data.get("steps", daily_log.steps)
    daily_log.water_liters = data.get("water_liters", daily_log.water_liters)
    daily_log.note = data.get("note", daily_log.note)

    db.session.commit()
    return {"status": "Success"}, 200


@app.route("/api/sleep_records", methods=["GET"])
def get_sleep_records():
    sleep_records = Sleep.query.all()
    return {"sleep_records": [serialize_sleep(sleep) for sleep in sleep_records]}


@app.route("/api/sleep_records", methods=["POST"])
def create_sleep_record():
    data = request.get_json()
    new_sleep = Sleep(
        sleep_type=data.get("sleep_type"),
        day_date=date.fromisoformat(data.get("day_date")),
        start_time=data.get("start_time"),
        end_time=data.get("end_time"),
        sleep_quality=data.get("sleep_quality"),
    )
    db.session.add(new_sleep)
    db.session.commit()
    return {"status": "Success"}, 201


@app.route("/api/sleep_records/<int:sleep_id>", methods=["DELETE"])
def delete_sleep_record(sleep_id):
    sleep_record = Sleep.query.get(sleep_id)
    if sleep_record is None:
        return {"error": "Sleep record not found."}, 404

    db.session.delete(sleep_record)
    db.session.commit()
    return {"status": "Success"}, 200


@app.route("/api/sleep_records/<int:sleep_id>", methods=["PUT"])
def update_sleep_record(sleep_id):
    sleep_record = Sleep.query.get(sleep_id)
    if sleep_record is None:
        return {"error": "Sleep record not found."}, 404

    data = request.get_json()
    sleep_record.sleep_type = data.get("sleep_type", sleep_record.sleep_type)
    sleep_record.start_time = data.get("start_time", sleep_record.start_time)
    sleep_record.end_time = data.get("end_time", sleep_record.end_time)
    sleep_record.sleep_quality = data.get(
        "sleep_quality", sleep_record.sleep_quality
    )

    db.session.commit()
    return {"status": "Success"}, 200


@app.route("/api/meals", methods=["GET"])
def get_meals():
    meals = Meal.query.all()
    return {"meals": [serialize_meal(meal) for meal in meals]}


@app.route("/api/meals", methods=["POST"])
def create_meal():
    data = request.get_json()
    new_meal = Meal(
        meal_type=data.get("meal_type"),
        day_date=date.fromisoformat(data.get("day_date")),
    )
    db.session.add(new_meal)
    db.session.commit()
    return {"status": "Success"}, 201


@app.route("/api/meals/<int:meal_id>", methods=["DELETE"])
def delete_meal(meal_id):
    meal = Meal.query.get(meal_id)
    if meal is None:
        return {"error": "Meal not found."}, 404

    db.session.delete(meal)
    db.session.commit()
    return {"status": "Success"}, 200


@app.route("/api/meals/<int:meal_id>", methods=["PUT"])
def update_meal(meal_id):
    meal = Meal.query.get(meal_id)
    if meal is None:
        return {"error": "Meal not found."}, 404

    data = request.get_json()
    meal.meal_type = data.get("meal_type", meal.meal_type)
    meal.day_date = date.fromisoformat(data.get("day_date", meal.day_date))

    db.session.commit()
    return {"status": "Success"}, 200


@app.route("/api/meals/<int:meal_id>/", methods=["POST"])
def add_food_to_meal(meal_id):
    meal = Meal.query.get(meal_id)
    if meal is None:
        return {"error": "Meal not found."}, 404

    data = request.get_json()
    food_id = data.get("food_id")
    food_item = Food.query.get(food_id)
    if food_item is None:
        return {"error": "Food item not found."}, 404

    meal.food_items.append(food_item)
    db.session.commit()
    return {"status": "Success"}, 201


@app.route("/api/meals/<int:meal_id>/food/<int:food_id>", methods=["DELETE"])
def remove_food_from_meal(meal_id, food_id):
    meal = Meal.query.get(meal_id)
    if meal is None:
        return {"error": "Meal not found."}, 404

    food_item = Food.query.get(food_id)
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
    foods = Food.query.all()
    return {"foods": [serialize_food(food) for food in foods]}


@app.route("/")
def check():
    return "Flask is working"

if __name__ == "__main__":
    app.run(debug=True)
