import time

from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__) # flask app

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db' # database path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False # disable warnings

db = SQLAlchemy(app) # sql database


class DailyLog(db.Model):
    date = db.Column(db.Date, primary_key=True)
    mood = db.Column(db.String(20))
    sleep_records = db.relationship(
        'Sleep', back_populates='daily_log', cascade='all, delete-orphan',
        order_by='Sleep.start_time'
    )
    meals = db.relationship('Meal', back_populates='daily_log', cascade='all, delete-orphan')
    body_weight_kg = db.Column(db.Float)
    steps = db.Column(db.Integer)
    water_liters = db.Column(db.Float)
    note = db.Column(db.String(2000))
    exercises = db.relationship(
        'Exercise', back_populates='daily_log', cascade='all, delete-orphan',
        order_by='Exercise.duration_minutes',
    )
    

class Meal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    daily_log = db.relationship('DailyLog', back_populates='meals')
    day_date = db.Column(db.Date, db.ForeignKey('daily_log.date'), nullable=False)
    meal_type = db.Column(db.String(12), nullable=False)
    food_items = db.relationship('Food', secondary='meal_food', backref='meals', cascade='all, delete-orphan')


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
    daily_log = db.relationship('DailyLog', back_populates='sleep_records')
    day_date = db.Column(db.Date, db.ForeignKey('daily_log.date'), nullable=False)
    start_time = db.Column(db.DateTime, primary_key=True)
    end_time = db.Column(db.DateTime, nullable=False)
    sleep_quality = db.Column(db.String(20), nullable=False)


class Exercise(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    duration_minutes = db.Column(db.Integer, nullable=False)
    daily_log = db.relationship('DailyLog', back_populates='exercises')
    day_date = db.Column(db.Date, db.ForeignKey('daily_log.date'), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)


class Exercise_Move(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    body_focus = db.Column(db.String(120), nullable=False)
    calories_burned_per_minute = db.Column(db.Integer, nullable=False)


table_meal_food = db.Table('meal_food',
    db.Column('meal_id', db.Integer, db.ForeignKey('meal.id'), primary_key=True),
    db.Column('food_id', db.Integer, db.ForeignKey('food.id'), primary_key=True)
)


@app.route('/api/time') # just for testing
def get_time():
    return {'time': time.time()}

@app.route('/') # default text to show in dev server if working
def check():
    return 'Flask is working'

if __name__ == '__main__':
    with app.app_context():  # for sql database operations
        db.create_all()      # create sql tables
    app.run(debug=True)