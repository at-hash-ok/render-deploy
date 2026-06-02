from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))
    verified = db.Column(db.Boolean, default=False)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(50), unique=True)
    name = db.Column(db.String(100))
    cnic = db.Column(db.String(20))
    class_name = db.Column(db.String(50))
    password = db.Column(db.String(50))

class Session(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_token = db.Column(db.String(100))
    class_name = db.Column(db.String(50))
    teacher_id = db.Column(db.Integer)
    start_time = db.Column(db.Integer)
    end_time = db.Column(db.Integer)
    lat = db.Column(db.Float)
    lng = db.Column(db.Float)

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer)
    student_id = db.Column(db.Integer)
    timestamp = db.Column(db.Integer)