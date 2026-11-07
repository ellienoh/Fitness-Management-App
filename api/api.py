import time
from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__) # flask app

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db' # database path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False # disable warnings

db = SQLAlchemy(app) # sql database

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