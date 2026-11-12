from flask import Flask
from flask_migrate import Migrate

if __package__:
    from .extensions import db
    from .models import DailyLog, Exercise, Exercise_Move, Food, Meal, Sleep
    from .routes import api_blueprint
else:
    from extensions import db
    from models import DailyLog, Exercise, Exercise_Move, Food, Meal, Sleep
    from routes import api_blueprint


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///site.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
migrate = Migrate(app, db)
app.register_blueprint(api_blueprint)

if __name__ == "__main__":
    app.run(debug=True)
