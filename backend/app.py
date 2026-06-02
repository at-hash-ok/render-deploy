from flask import Flask, request, jsonify, render_template
from models import db, Teacher, Student, Session, Attendance
from utils import *
import time, uuid

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SECRET_KEY"] = SECRET_KEY

db.init_app(app)

with app.app_context():
    db.create_all()

# ---------------- PAGES ----------------
@app.route("/")
def home():
    return "QR Attendance System"

@app.route("/teacher_login")
def teacher_login():
    return render_template("teacher_login.html")

@app.route("/student_login")
def student_login():
    return render_template("student_login.html")

@app.route("/teacher_register")
def teacher_register():
    return render_template("teacher_register.html")

@app.route("/add_student")
def add_student_page():
    return render_template("add_student.html")

@app.route("/create_session")
def create_session_page():
    return render_template("create_session.html")

@app.route("/teacher_dashboard")
def dashboard():
    return render_template("teacher_dashboard.html")

@app.route("/qr_display")
def qr_display():
    session_id = request.args.get("session_id")
    return render_template("qr_display.html", session_id=session_id)

@app.route("/scan")
def scan():
    return render_template("scan.html")

# ---------------- REGISTER ----------------
@app.route("/teacher/register", methods=["POST"])
def register():
    data = request.json

    teacher = Teacher(
        name=data["name"],
        email=data["email"],
        password=hash_pw(data["password"])
    )

    db.session.add(teacher)
    db.session.commit()

    return jsonify({"message": "Registered successfully"})

# ---------------- LOGIN ----------------
@app.route("/teacher/login", methods=["POST"])
def login():
    data = request.json

    t = Teacher.query.filter_by(email=data["email"]).first()

    if t and check_pw(data["password"], t.password):
        token = generate_token(t.id)
        return jsonify({"message": "Login success", "token": token})

    return jsonify({"message": "Invalid credentials"}), 401

# ---------------- ADD STUDENT ----------------
@app.route("/teacher/add_student", methods=["POST"])
def add_student():
    d = request.json

    s = Student(
        student_id=d["student_id"],
        name=d["name"],
        cnic=d["cnic"],
        class_name=d["class_name"],
        password=d["cnic"]
    )

    db.session.add(s)
    db.session.commit()

    return jsonify({"message": "Student added"})

# ---------------- CREATE SESSION ----------------
@app.route("/teacher/create_session", methods=["POST"])
def create_session():
    try:
        d = request.json

        print("SESSION REQUEST:", d)  # DEBUG

        token = d.get("token")
        class_name = d.get("class_name")
        lat = d.get("lat")
        lng = d.get("lng")

        teacher_id = verify_token(token)

        if not teacher_id:
            return jsonify({"message": "Unauthorized"}), 401

        if not class_name:
            return jsonify({"message": "Class name required"}), 400

        session_token = str(uuid.uuid4())

        s = Session(
            session_token=session_token,
            class_name=class_name,
            teacher_id=teacher_id,
            start_time=int(time.time()),
            end_time=int(time.time()) + 600,
            lat=lat,
            lng=lng
        )

        db.session.add(s)
        db.session.commit()
        print("SESSION CREATED ID =", s.id)
        return jsonify({
            "session_id": s.id,
            "message": "Session created"
        })
          
    except Exception as e:
        print("ERROR:", e)
        return jsonify({"message": "Server error"}), 500
    #---------------------S-LOGIN---------------------------
# ---------------- STUDENT LOGIN ----------------
@app.route("/student/login", methods=["POST"])
def student_login_api():

    data = request.json

    student = Student.query.filter_by(
        student_id=data.get("student_id")
    ).first()

    if not student:
        return jsonify({"message": "Student not found"}), 404

    # Login using Student ID + CNIC
    if student.cnic == data.get("cnic"):

        return jsonify({
            "message": "Login successful",
            "student_id": student.student_id,
            "class_name": student.class_name
        })

    return jsonify({"message": "Invalid CNIC"}), 401

# ---------------- ATTENDANCE ----------------
@app.route("/student/mark", methods=["POST"])
def mark():
    try:
        d = request.get_json(force=True) 
        print("DATA:", d)

        # ---------- QR PARSING ----------
        raw = d.get("session_id")

        print("RAW QR =", raw)

        if not raw:
            return jsonify({"message": "Invalid QR"}), 400

        parts = str(raw).split("|")

        print("PARTS =", parts)

        if len(parts) < 2:
            return jsonify({"message": "Invalid QR format"}), 400

        try:
            session_id = int(parts[1])

            print("SESSION ID =", session_id)

        except ValueError:
            return jsonify({"message": "Invalid session ID"}), 400

        # continue rest of code...

        # ---------- STUDENT ----------
        student_id = d.get("student_id")

        if not student_id:
            return jsonify({"message": "Student ID missing"}), 400

        # ---------- GPS ----------
        lat = d.get("lat")
        lng = d.get("lng")

        if lat is None or lng is None:
            return jsonify({"message": "GPS missing"}), 400

        # ---------- DATABASE ----------
        s = Session.query.get(session_id)
        
        student = Student.query.filter_by(
            student_id=student_id
        ).first()

        if not s:
            return jsonify({"message": "Session not found"}), 404

        if not student:
            return jsonify({"message": "Student not found"}), 404

        # ---------- TIME ----------
        if time.time() > s.end_time:
            return jsonify({"message": "Session expired"}), 403

        # ---------- CLASS ----------
        if student.class_name != s.class_name:
            return jsonify({"message": "Wrong class"}), 403

        # ---------- TEACHER LOCATION ----------
        if s.lat is None or s.lng is None:
            return jsonify({"message": "Teacher location missing"}), 400

        # ---------- DISTANCE ----------
        dist = distance(
            float(lat),
            float(lng),
            float(s.lat),
            float(s.lng)
        )

        if dist > 10:
            return jsonify({"message": "Out of range"}), 403

        # ---------- DUPLICATE ----------
        exist = Attendance.query.filter_by(
            student_id=student.id,
            session_id=s.id
        ).first()

        if exist:
            return jsonify({"message": "Already marked"}), 200

        # ---------- SAVE ----------
        attendance = Attendance(
            session_id=s.id,
            student_id=student.id,
            timestamp=int(time.time())
        )

        db.session.add(attendance)
        db.session.commit()

        return jsonify({
            "message": "Attendance marked successfully"
        }), 200

    except Exception as e:
        print("MARK ERROR:", e)
        return jsonify({
            "message": str(e)
        }), 500
# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

    const BASE_URL = window.location.origin;





<!DOCTYPE html>
<html>
<head>
    <title>Admin Register</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">

    <style>
        .input-group button{
            width: 45px;
            border: none;
            background: #eee;
            cursor: pointer;
        }
    </style>
</head>

<body class="bg-light">

<div class="container mt-5">

<div class="card p-4 w-50 mx-auto">

<h3 class="text-center">Admin Registration</h3>

<input id="name" class="form-control mt-2" placeholder="Name / Admin / HOD">

<input id="department" class="form-control mt-2" placeholder="Department Name">

<input id="cnic" class="form-control mt-2" placeholder="CNIC (will be Login ID)">

<input id="email" class="form-control mt-2" placeholder="Email">

<button class="btn btn-info mt-2 w-100" onclick="sendOTP()">Send OTP</button>

<input id="otp" class="form-control mt-2" placeholder="Enter OTP">

<button class="btn btn-success mt-2 w-100" onclick="verifyOTP()">
    Verify OTP
</button>

<p id="otpStatus" class="mt-2"></p>

<!-- 🔐 PASSWORD WITH EYE -->
<label class="mt-2">Password</label>
<div class="input-group">
    <input id="password" type="password" class="form-control" placeholder="Password">
    <button type="button" onclick="togglePassword('password')">👁</button>
</div>

<!-- 🔐 CONFIRM PASSWORD WITH EYE -->
<label class="mt-2">Confirm Password</label>
<div class="input-group">
    <input id="confirm" type="password" class="form-control" placeholder="Confirm Password">
    <button type="button" onclick="togglePassword('confirm')">👁</button>
</div>

<button class="btn btn-primary mt-3 w-100" onclick="register()">Register</button>

<p id="msg" class="text-danger mt-2"></p>

</div>
</div>