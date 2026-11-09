
from datetime import date

from flask import Flask, request
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)  # flask app

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///site.db"  # database path
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False  # disable warnings

db = SQLAlchemy(app)  # sql database
migrate = Migrate(app, db)  # database migration tool

MOOD_TYPES = ["bad", "poor", "average", "good", "great"]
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
    body_weight_kg = db.Column(db.Float, nullable=True)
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
        "body_weight_kg": daily_log.body_weight_kg,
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
    daily_logs = DailyLog.query.all()
    return {"daily_logs": [serialize_daily_log(log) for log in daily_logs]}


@app.route("/api/daily_logs", methods=["POST"])
def create_daily_log():
    data = request.get_json()
    new_log = DailyLog(
        date=date.fromisoformat(data.get("date")),
        mood=data.get("mood"),
        body_weight_kg=data.get("body_weight_kg"),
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
    daily_log.body_weight_kg = data.get("body_weight_kg", daily_log.body_weight_kg)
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


@app.route("/")
def check():
    return "Flask is working"

if __name__ == "__main__":
    app.run(debug=True)
