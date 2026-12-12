if __package__:
    from .extensions import db
else:
    from extensions import db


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
    )


class Meal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    daily_log = db.relationship("DailyLog", back_populates="meals")
    day_date = db.Column(db.Date, db.ForeignKey("daily_log.date"), nullable=False)
    meal_type = db.Column(db.String(12), nullable=False)
    food_items = db.relationship(
        "Food", secondary="meal_food", backref="meals"
    )
    __table_args__ = (
        db.Index("index_meal_day_date_meal_type", "day_date", "meal_type"),
    )


class Food(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    calories = db.Column(db.Integer, nullable=False)
    protein_g = db.Column(db.Integer, nullable=False)
    carbs_g = db.Column(db.Integer, nullable=False)
    fat_g = db.Column(db.Integer, nullable=False)
    __table_args__ = (
        db.Index("index_food_name", "name"),
    )


class Sleep(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sleep_type = db.Column(db.String(12), nullable=False)
    daily_log = db.relationship("DailyLog", back_populates="sleep_records")
    day_date = db.Column(db.Date, db.ForeignKey("daily_log.date"), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    sleep_quality = db.Column(db.String(20), nullable=False)
    __table_args__ = (
        db.Index("index_sleep_day_date_start_time", "day_date", "start_time"),
    )


class Exercise(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    daily_log = db.relationship("DailyLog", back_populates="exercises")
    day_date = db.Column(db.Date, db.ForeignKey("daily_log.date"), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    exercise_moves = db.relationship(
        "Exercise_Move", secondary="exercise_move_assignment", back_populates="exercises"
    )
    __table_args__ = (
        db.Index("index_exercise_day_date", "day_date"),
    )


class Exercise_Move(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    body_focus = db.Column(db.String(120), nullable=False)
    calories_burned_per_minute = db.Column(db.Integer, nullable=False)
    exercises = db.relationship(
        "Exercise", secondary="exercise_move_assignment", back_populates="exercise_moves"
    )
    __table_args__ = (
        db.Index("index_exercise_move_name", "name"),
        db.Index("index_exercise_move_body_focus_name", "body_focus", "name"),
    )


table_meal_food = db.Table(
    "meal_food",
    db.Column("meal_id", db.Integer, db.ForeignKey("meal.id"), primary_key=True),
    db.Column("food_id", db.Integer, db.ForeignKey("food.id"), primary_key=True),
    db.Index("index_meal_food_food_id", "food_id"),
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
    db.Column(
        "duration_minutes", db.Integer, nullable=False
    ),
    db.Index("index_exercise_move_assignment_move_id", "exercise_move_id"),
)
