
from models import db, Admin, Teacher, Student, Course, Class, Session, Attendance
from services.auth_service import hash_password, verify_password, generate_token, decode_token
import time, uuid
from flask_mail import Mail, Message 
import random
from utils import check_pw
from flask import Flask, request, jsonify, render_template, session,redirect

from models import Assignment,AttendanceSession
import os
from werkzeug.utils import secure_filename
from flask import redirect, flash
from werkzeug.security import generate_password_hash
import qrcode
import base64
from io import BytesIO
from flask import Flask
from flask_cors import CORS
from models import AssignedCourse

app = Flask(__name__)
app.secret_key = "123456"
CORS(app)
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True

app.config['MAIL_USERNAME'] = 'AT9653503@gmail.com'
app.config['MAIL_PASSWORD'] = 'fdih upmm fomm yqrq'
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SECRET_KEY"] = "super_secret"

app.config["SECRET_KEY"] = "super_secret_key_123"

app.config['SESSION_COOKIE_SAMESITE'] = "Lax"
app.config['SESSION_COOKIE_SECURE'] = False

db.init_app(app)
# =====================
from models import *

mail = Mail(app)
otp_store = {}
verified_emails = {}

@app.route("/reset-db")
def reset_db():
    try:
        with app.app_context():
            db.drop_all()
            db.create_all()
        return "DB Reset Done Successfully"
    except Exception as e:
        return str(e)

@app.route("/")
def home():
    return "FYP Attendance System Running"

# ADMIN
@app.route("/admin/login")
def admin_login_page():
    return render_template("admin/admin_login.html")

@app.route("/admin/register")
def admin_register_page():
    return render_template("admin/register.html")
@app.route("/admin/assign")
def assign_page():

    if "admin_id" not in session:
        return redirect("/admin/login")

    return render_template("admin/assign.html")



# TEACHER
@app.route("/admin/teacher_login")
def teacher_login_page():
    return render_template("admin/teacher_login.html")



# STUDENT




@app.route("/admin/student_scan")
def student_scan():
    return render_template("admin/student_scan.html")

@app.route("/admin/send-otp", methods=["POST"])
def send_otp():

    data = request.json
    email = data["email"]

    otp = str(random.randint(1000,9999))
    otp_store[email] = otp

    try:
        msg = Message(
            subject="Admin Registration OTP",
            sender=app.config['MAIL_USERNAME'],
            recipients=[email]
        )

        msg.body = f"Your OTP is: {otp}"

        mail.send(msg)

        return jsonify({"message":"OTP sent successfully"})

    except Exception as e:
        print("MAIL ERROR:", e)
        return jsonify({"message":"Email sending failed"}), 500



# QR PAGE
@app.route("/qr_display")
def qr_display():
    session_id = request.args.get("session_id")
    return render_template("admin/attendance.html", session_id=session_id)

@app.route("/admin/verify-otp", methods=["POST"])
def verify_otp():

    data = request.json

    print("VERIFY DATA:", data)

    email = data.get("email")
    otp = data.get("otp")

    if not email:
        return jsonify({"message":"Email missing"}),400

    if not otp:
        return jsonify({"message":"OTP missing"}),400

    if email not in otp_store:
        return jsonify({"message":"OTP not found"}),400

    if otp_store[email] == otp:

        verified_emails[email] = True

        return jsonify({"message":"OTP verified"})

    return jsonify({"message":"Invalid OTP"}),400
# =====================
@app.route("/admin/register", methods=["POST"])
def admin_register():

    try:

        d = request.get_json()

        email = d["email"]

        if not verified_emails.get(email):
            return jsonify({
                "message": "Verify OTP first"
            }), 400

        admin = Admin(
            name=d["name"],
            department=d["department"],
            cnic=d["cnic"],
            email=email,
            password=hash_password(d["password"])
        )

        db.session.add(admin)
        db.session.commit()

        otp_store.pop(email, None)
        verified_emails.pop(email, None)

        return jsonify({
            "message": "registered successfully"
        })

    except Exception as e:

        db.session.rollback()

        print("REGISTER ERROR:", str(e))

        return jsonify({
            "message": str(e)
        }), 500
    
# AUTH APIs

@app.route("/admin/login", methods=["POST"])
def admin_login():

    try:
        data = request.get_json()

        print("LOGIN DATA:", data)

        if not data:
            return jsonify({"message": "No data received"}), 400

        cnic = data.get("cnic")
        password = data.get("password")

        if not cnic or not password:
            return jsonify({"message": "Missing fields"}), 400

        admin = Admin.query.filter_by(cnic=cnic).first()

        if admin is None:
            return jsonify({"message": "Admin not found"}), 404

        # SAFE PASSWORD CHECK (avoid crash)
        try:
            if not check_pw(password, admin.password):
                return jsonify({"message": "Invalid credentials"}), 401
        except Exception as e:
            print("PASSWORD CHECK ERROR:", e)
            return jsonify({"message": "password system error"}), 500

        session["admin_id"] = admin.id

        return jsonify({
           "success": True,
           "message": "Login Successful",
           "admin_id": admin.id
})

        

    except Exception as e:
        print("LOGIN SERVER ERROR:", str(e))
        return jsonify({"message": "server error"}), 500
#========================

@app.route("/admin/dashboard")
def admin_dashboard():

    if "admin_id" not in session:
        return redirect("/admin/login")

    admin = Admin.query.get(session["admin_id"])

    teachers = Teacher.query.count()
    courses = Course.query.count()
    classes = Class.query.count()

    assigned_courses = db.session.query(
        Assignment.id,
        Teacher.name.label("teacher_name"),
        Teacher.id.label("teacher_id"),
        Course.name.label("course_name"),
        Class.name.label("class_name")
    ).join(
        Teacher, Assignment.teacher_id == Teacher.id
    ).join(
        Course, Assignment.course_id == Course.id
    ).join(
        Class, Assignment.class_id == Class.id
    ).all()

    return render_template(
        "admin/dashboard.html",
        admin=admin,
        teachers=teachers,
        courses=courses,
        classes=classes,
        assigned_courses=assigned_courses
    )
# =====================

@app.route("/admin/teachers")
def admin_teachers():

    if "admin_id" not in session:
        return redirect("/admin/login")

    teachers = Teacher.query.all()

    return render_template("admin/teachers.html", teachers=teachers)

#====================

@app.route("/admin/add_teacher", methods=["POST"])
def add_teacher():

    try:
        data = request.get_json()

        print("TEACHER DATA:", data)

        if not data:
            return jsonify({"message": "No data received"}), 400

        if not data.get("teacher_id") or not data.get("name"):
            return jsonify({"message": "Missing fields"}), 400

        t = Teacher(
    teacher_id=data.get("teacher_id"),   # ✅ NOW FIXED
    name=data.get("name"),
    email=data.get("email"),
    cnic=data.get("cnic"),
    address=data.get("address"),
    subject=data.get("subject"),
    degree=data.get("degree"),
    blood=data.get("blood"),
    gender=data.get("gender"),
    city=data.get("city"),
    password=hash_password(data.get("password"))
)
        db.session.add(t)
        db.session.commit()

        return jsonify({"message": "teacher added"})

    except Exception as e:
        print("ERROR:", e)
        return jsonify({"message": str(e)}), 500
#=======================

@app.route("/admin/delete_teacher/<string:teacher_id>", methods=["DELETE"])
def delete_teacher(teacher_id):

    Teacher.query.filter_by(teacher_id=teacher_id).first()

    if not Teacher:
        return jsonify({"message":"Teacher not found"}),404

    db.session.delete(Teacher)
    db.session.commit()

    return jsonify({"message":"Teacher deleted"})

#=======================

@app.route("/admin/delete_teacher/<string:teacher_id>")
def get_teacher(teacher_id):

    Teacher.query.filter_by(teacher_id=teacher_id).first()
    if not Teacher:
        return jsonify({"message":"Teacher not found"}),404

    return jsonify({
        "id": Teacher.id,
        "name": Teacher.name,
        "email": Teacher.email,
        "cnic": Teacher.cnic,
        "address": Teacher.address,
        "subject": Teacher.subject,
        "degree": Teacher.degree,
        "blood": Teacher.blood,
        "city": Teacher.city
    })

#=======================

@app.route("/admin/update_teacher/<string:teacher_id>", methods=["PUT"])
def update_teacher(teacher_id):

    Teacher.query.filter_by(teacher_id=teacher_id).first()

    if not Teacher:
        return jsonify({"message":"Teacher not found"}),404

    data = request.json

    Teacher.name = data["name"]
    Teacher.email = data["email"]
    Teacher.cnic = data["cnic"]
    Teacher.address = data["address"]
    Teacher.subject = data["subject"]
    Teacher.degree = data["degree"]
    Teacher.blood = data["blood"]
    Teacher.city = data["city"]

    db.session.commit()

    return jsonify({"message":"Teacher updated"})

#=======================

@app.route("/admin/courses")
def admin_courses():

    if "admin_id" not in session:
        return redirect("/admin/login")

    courses = Course.query.all()

    return render_template("admin/courses.html", courses=courses)

#=======================

@app.route("/admin/add_course", methods=["POST"])
def add_course():

    data = request.json

    course = Course(
        name=data["name"],
        code=data["code"]
    )

    db.session.add(course)
    db.session.commit()

    return jsonify({"message": "course added"})

#=======================

@app.route("/admin/delete_course/<int:id>", methods=["POST"])
def delete_course(id):

    course = Course.query.get(id)

    if not course:
        return jsonify({"message": "Not found"}), 404

    db.session.delete(course)
    db.session.commit()

    return jsonify({"message": "course deleted"})

#=======================

@app.route("/admin/classes")
def admin_classes():

    if "admin_id" not in session:
        return redirect("/admin/login")

    classes = Class.query.all()

    return render_template("admin/classes.html", classes=classes)

#=======================

@app.route("/admin/add_class", methods=["POST"])
def add_class():

    data = request.json

    c = Class(
        name=data["name"]
    )

    db.session.add(c)
    db.session.commit()

    return jsonify({"message": "class added"})

#=======================

@app.route("/admin/delete_class/<int:id>", methods=["POST"])
def delete_class(id):

    c = Class.query.get(id)

    if not c:
        return jsonify({"message": "Class not found"}), 404

    db.session.delete(c)
    db.session.commit()

    return jsonify({"message": "class deleted"})

#=======================

@app.route("/admin/settings")
def admin_settings():

    if "admin_id" not in session:
        return redirect("/admin/login")

    admin = Admin.query.get(session["admin_id"])

    return render_template("admin/settings.html", admin=admin)

#=======================

@app.route("/admin/update_settings", methods=["POST"])
def update_settings():

    if "admin_id" not in session:
        return jsonify({"message": "unauthorized"}), 401

    data = request.json

    admin = Admin.query.get(session["admin_id"])

    if not admin:
        return jsonify({"message": "admin not found"}), 404

    admin.name = data.get("name")
    admin.email = data.get("email")
    admin.department = data.get("department")

    # optional password update
    if data.get("password"):
        admin.password = hash_password(data["password"])

    db.session.commit()

    return jsonify({"message": "settings updated"})

#=======================

@app.route("/admin/assign", methods=["POST"])
def assign():

    try:
        data = request.get_json()
        print("ASSIGN DATA:", data)

        if not data:
            return jsonify({"message": "No data"}), 400

        teacher_id = data.get("teacher_id")
        course_id = data.get("course_id")
        class_id = data.get("class_id")

        if not teacher_id or not course_id or not class_id:
            return jsonify({"message": "Missing fields"}), 400

        a = Assignment(
            teacher_id=teacher_id,
            course_id=course_id,
            class_id=class_id
        )

        db.session.add(a)
        db.session.commit()

        return jsonify({"message": "assigned successfully"})

    except Exception as e:
        print("ASSIGN ERROR:", e)
        return jsonify({"message": str(e)}), 500

#=======================

@app.route("/admin/update-assigned-course", methods=["POST"])
def update_assigned_course():

    data = request.get_json()

    course = AssignedCourse.query.get(data["id"])

    if not course:
        return jsonify({"success": False, "message": "Not found"}), 404

    course.teacher_id = data["teacher_id"]
    Course.teacher_name = data["teacher_name"]
    course.course_name = data["course_name"]
    course.class_name = data["class_name"]

    db.session.commit()

    return jsonify({"success": True, "message": "Updated successfully"})
#=======================

@app.route("/admin/delete-assigned-course/<int:id>", methods=["DELETE"])
def delete_assigned_course(id):

    course = Assignment.query.get(id)

    if not course:
        return jsonify({
            "success": False,
            "message": "Course not found"
        })

    db.session.delete(course)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Assigned course removed successfully"
    })

#-----------------------

@app.route("/admin/assignments")
def get_assignments():

    data = db.session.query(Assignment, Teacher, Course, Class)\
        .join(Teacher, Assignment.teacher_id == Teacher.id)\
        .join(Course, Assignment.course_id == Course.id)\
        .join(Class, Assignment.class_id == Class.id)\
        .all()

    result = []

    for a, t, c, cl in data:
        result.append({
            "id": a.id,
            "teacher": t.name,
            "course": c.name,
            "class": cl.name
        })

    return jsonify(result)
#=======================

@app.route("/admin/get_assignment_data")
def get_assignment_data():

    teachers = Teacher.query.all()
    courses = Course.query.all()
    classes = Class.query.all()

    return jsonify({
        "teachers":[{"id":t.id,"name":t.name} for t in teachers],
        "courses":[{"id":c.id,"name":c.name} for c in courses],
        "classes":[{"id":cl.id,"name":cl.name} for cl in classes]
    })

#=======================
#=======================

@app.route("/admin/delete_assign/<int:id>", methods=["POST"])
def delete_assign(id):

    a = Assignment.query.get(id)

    if not a:
        return jsonify({"message":"not found"}),404

    db.session.delete(a)
    db.session.commit()

    return jsonify({"message":"deleted"})

#=======================



@app.route("/admin/upload-profile-pic", methods=["POST"])
def upload_profile_pic():

    file = request.files["image"]
    teacher_id = request.form["teacher_id"]

    if file:
        filename = secure_filename(file.filename)
        path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(path)

        # save only relative path
        db_path = f"/static/uploads/{filename}"

        teacher = Teacher.query.get(teacher_id)
        teacher.profile_pic = db_path

        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Profile updated successfully",
            "path": db_path
        })

    return jsonify({"success": False, "message": "No file uploaded"})

#-----------------------

@app.route("/admin/teacher_profile", methods=["GET", "POST"])
def teacher_profile():

    if "teacher_id" not in session:
        return redirect("/admin/teacher_login")

    teacher = Teacher.query.get(session["teacher_id"])

    if request.method == "POST":

        try:
            teacher.name = request.form.get("name")
            teacher.email = request.form.get("email")
            teacher.address = request.form.get("address")
            teacher.city = request.form.get("city")

            new_password = request.form.get("password")

            if new_password and new_password.strip() != "":
                teacher.password = hash_password(new_password)

            db.session.commit()

            return render_template(
                "admin/teacher_profile.html",
                teacher=teacher,
                message="Profile updated successfully"
            )

        except Exception as e:
            print("UPDATE ERROR:", e)

            return render_template(
                "teacher/profile.html",
                teacher=teacher,
                message="Something went wrong"
            )

    return render_template("admin/teacher_profile.html", teacher=teacher)

#=======================
@app.route("/admin/teacher_login-api", methods=["POST"])
def teacher_login_api():

    try:
        data = request.get_json()

        if not data:
            return jsonify({"message": "No data received"}), 400

        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            return jsonify({"message": "Email and password required"}), 400

        teacher = Teacher.query.filter_by(email=email).first()

        if not teacher:
            return jsonify({"message": "Teacher not found"}), 404

        # If password stored hashed
        if not verify_password(password, teacher.password):
            return jsonify({"message": "Invalid password"}), 401

        # Create Session
        session["teacher_id"] = teacher.id
        session["teacher_name"] = teacher.name
        session["teacher_email"] = teacher.email

        return jsonify({
          "message": "login success",

            "teacher_id": teacher.id,
            "teacher_name": teacher.name
        })

    except Exception as e:
        print("TEACHER LOGIN ERROR:", e)
        return jsonify({
            "message": "server error"
        }), 500
    

@app.route("/teacher/logout")
def teacher_logout():
    session.pop("teacher_id", None)
    return redirect("/admin/teacher_login")
    #============================



    #============================
    
@app.route("/admin/teacher/dashbooard")
def teacher_dashbooard():

    if "teacher_id" not in session:
        return redirect("/admin/teacher_login")

    teacher_id = session["teacher_id"]

    teacher = Teacher.query.get(teacher_id)

    if not teacher:
        session.clear()
        return redirect("/admin/teacher_login")

    # All students (for dashboard table/search)
    all_students = Student.query.all()

    print("DASHBOARD STUDENTS:", len(all_students))

    # Teacher assignments
    assignments = Assignment.query.filter_by(
        teacher_id=teacher_id
    ).all()

    assigned_classes = []
    assigned_courses = []

    total_students = 0

    for a in assignments:

        cls = Class.query.get(a.class_id)
        course = Course.query.get(a.course_id)

        if cls:

            assigned_classes.append(cls)

            student_count = Student.query.filter_by(
                class_name=cls.name
            ).count()

            total_students += student_count

        if course:
            assigned_courses.append(course)

    recent_students = Student.query.order_by(
        Student.id.desc()
    ).limit(10).all()

    return render_template(
        "admin/teacher_dashbooard.html",

        teacher=teacher,

        # Students table
        students=all_students,

        # Statistics
        total_classes=len(assigned_classes),
        total_courses=len(assigned_courses),
        total_students=total_students,

        # Data
        assigned_classes=assigned_classes,
        assigned_courses=assigned_courses,
        recent_students=recent_students,
        assignments=assignments
    )
    
    #============================

@app.route("/admin/assign_roles", methods=["POST"])
def assign_roles():

    data = request.json

    for item in data:

        student = Student.query.filter_by(
            student_id=item["student_id"]
        ).first()

        if student:

            student.role = item["role"]

    db.session.commit()

    return jsonify({
        "message": "Roles updated successfully"
    })

    #============================

@app.route("/test_students")
def test_students():

    students = Student.query.all()

    for s in students:
        print(
            s.student_id,
            s.name,
            s.class_name
        )

    return f"Total Students = {len(students)}"

    #----------------------------

@app.route("/admin/class_students/<class_name>")
def class_students(class_name):

    students = Student.query.filter_by(
        class_name=class_name
    ).all()

    data = []

    for s in students:
        data.append({
            "student_id": s.student_id,
            "name": s.name,
            "cnic": s.cnic,
            "email": s.email,
            "gender": s.gender,
            "city": s.city,
            "class_name": s.class_name
        })

    return jsonify(data)

    #============================


@app.route("/student/login", methods=["POST"])
def student_login_api():
    d = request.json

    s = Student.query.filter_by(student_id=d["student_id"]).first()

    if s and s.password == d["password"]:
        return jsonify({"message":"login success","student_id":s.student_id})

    return jsonify({"message":"invalid"}),401


# =====================

@app.route("/admin/my-classes")
def admin_my_classes():

    if "teacher_id" not in session:
        return redirect("/teacher/login")

    teacher_id = session["teacher_id"]

    assignments = Assignment.query.filter_by(
        teacher_id=teacher_id
    ).all()

    class_cards = []

    for a in assignments:

        cls = Class.query.get(a.class_id)
        course = Course.query.get(a.course_id)

        student_count = Student.query.filter_by(
            class_name=cls.name
        ).count() if cls else 0

        class_cards.append({
            "class_name": cls.name if cls else "N/A",
            "course_name": course.name if course else "N/A",
            "class_id": cls.id if cls else 0,
            "students": student_count
        })

    return render_template(
        "admin/my_classes.html",
        class_cards=class_cards
    )

# ADD STUDENT
# =====================
@app.route("/admin/add_student", methods=["POST"])
def admin_add_student():

    data = request.json

    s = Student(
        student_id=data["student_id"],
        name=data["name"],
        cnic=data["cnic"],
        email=data["email"],
        gender=data["gender"],
        city=data["city"],
        class_name=data["class_name"],
        password=data["cnic"][-6:]
    )

    db.session.add(s)
    db.session.commit()

    return jsonify({"message": "student added"})
# =====================

@app.route("/admin/class/<int:class_id>/attendance")
def class_attendance(class_id):

    students = Student.query.filter_by(class_id=class_id).all()

    sessions = AttendanceSession.query.filter_by(class_id=class_id).all()

    total_sessions = len(sessions)

    result = []

    for s in students:

        present_count = Attendance.query.join(AttendanceSession).filter(
            Attendance.student_id == s.student_id,
            Attendance.status == "Present",
            AttendanceSession.class_id == class_id
        ).count()

        percentage = 0

        if total_sessions > 0:
            percentage = (present_count / total_sessions) * 100

        result.append({
            "student": s,
            "present": present_count,
            "total": total_sessions,
            "percentage": round(percentage, 2)
        })

    return render_template(
        "admin/attendance_report.html",
        data=result,
        class_id=class_id
    )
#=====================

@app.route("/admin/attendance")
def attendance_page():

    classes = Class.query.all()

    print("CLASSES FROM DB:", classes)  # DEBUG

    return render_template(
        "admin/attendance.html",
        classes=classes,
        data=[]
    )

# CREATE SESSION
# =====================

@app.route("/admin/create_session", methods=["POST"])
def create_session():

    d = request.json

    token_data = decode_token(d["token"])

    if not token_data:
        return jsonify({"message": "unauthorized"}), 401

    new_session = Session(
        class_name=d["class_name"],
        teacher_id=token_data["user_id"],
        start_time=int(time.time()),
        end_time=int(time.time()) + 300,
        token=str(uuid.uuid4())   # ✅ FIXED HERE
    )

    db.session.add(new_session)
    db.session.commit()

    qr_link = f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={new_session.token}"

    return jsonify({
        "session_id": new_session.id,
        "qr": qr_link
    })

# =====================

# SHOW LOGIN PAGE
@app.route("/admin/student_login", methods=["GET"])
def student_login_page():
    return render_template("admin/student_login.html")

# LOGIN API (ONLY POST)
@app.route("/admin/student_login", methods=["POST"])
def student_login():

    data = request.get_json()

    student = Student.query.filter_by(email=data.get("email")).first()

    if not student:
        return jsonify({"success": False, "message": "Student not found"})

    if student.password != data.get("password"):
        return jsonify({"success": False, "message": "Invalid password"})

    session["student_id"] = student.id

    return jsonify({
        "success": True,
        "student_id": student.id,
        "message": "login success"
    })

# ATTENDANCE MARKING (FINAL FIX)

@app.route("/admin/student_dashboard")
def student_dashboard():

    if "student_id" not in session:
        return redirect("/admin/student_login")

    student_id = session["student_id"]

    # Get student
    student = Student.query.get(student_id)

    if not student:
        return redirect("/student/login")

    # Default image
    if not getattr(student, "image", None):
        student.image = "/static/images/default-user.png"

    # Get attendance records
    attendance = Attendance.query.filter_by(
        student_id=student_id
    ).all()

    # Today's attendance status
    today_status = None

    today = datetime.utcnow().date()

    today_record = Attendance.query.filter(
        Attendance.student_id == student_id,
        db.func.date(Attendance.timestamp) == today
    ).first()

    if today_record:
        today_status = today_record.status

    # Course-wise attendance summary
    course_data = {}

    for record in attendance:

        course = record.course

        if course not in course_data:

            course_data[course] = {
                "course": course,
                "teacher": record.teacher_name,
                "total": 0,
                "present": 0
            }

        course_data[course]["total"] += 1

        if record.status == "Present":
            course_data[course]["present"] += 1

    attendance_summary = []

    for item in course_data.values():

        total = item["total"]
        present = item["present"]

        percentage = round((present / total) * 100, 2) if total > 0 else 0

        if percentage >= 80:
            status = "Excellent"
        elif percentage >= 60:
            status = "Average"
        else:
            status = "Poor"

        attendance_summary.append({
            "course": item["course"],
            "teacher": item["teacher"],
            "percentage": percentage,
            "status": status
        })

    return render_template(
        "admin/student_dashboard.html",
        student=student,
        attendance=attendance,
        today_status=today_status,
        attendance_summary=attendance_summary
    )




# =====================

@app.route("/admin/update-profile", methods=["POST"])
def update_profile():

    if "student_id" not in session:
        return jsonify({"success": False, "message": "Unauthorized"}), 401

    student = Student.query.get(session["student_id"])

    if not student:
        return jsonify({"success": False, "message": "Student not found"}), 404

    try:
        student.name = request.form.get("name")
        student.email = request.form.get("email")
        student.cnic = request.form.get("cnic")
        student.city = request.form.get("city")

        image = request.files.get("image")

        if image and image.filename:
            filename = secure_filename(image.filename)

            upload_path = os.path.join(app.root_path, "static/uploads")
            os.makedirs(upload_path, exist_ok=True)

            filepath = os.path.join(upload_path, filename)
            image.save(filepath)

            student.image = "/static/uploads/" + filename

        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Profile updated successfully"
        })

    except Exception as e:
        db.session.rollback()
        print("UPDATE ERROR:", e)

        return jsonify({
            "success": False,
            "message": "Server error"
        }), 500
#======================

@app.route("/admin/mark-attendance", methods=["POST"])
def mark_attendance():

    data = request.get_json()

    qr = data.get("qr")

    if not qr:
        return jsonify({"success": False, "message": "Invalid QR"}), 400

    session_data = Session.query.filter_by(token=qr).first()

    if not session_data:
        return jsonify({"success": False, "message": "Invalid session"}), 404

    current_time = int(time.time())

    if current_time > session_data.end_time:
        return jsonify({"success": False, "message": "Session expired"}), 403

    att = Attendance(
        student_id=session["student_id"],
        teacher_id=session_data.teacher_id,
        class_name=session_data.class_name,
        course=session_data.class_name,
        status="Present",
        timestamp=datetime.utcnow()
    )

    db.session.add(att)
    db.session.commit()

    return jsonify({"success": True, "message": "Attendance marked"})
# =====================

@app.route("/student/logout")
def student_logout():

    session.clear()

    return redirect("/admin/student_login")

# RUN
@app.route("/test")
def test():
    return "OK"
# =====================

if __name__ == "__main__":
     app.run(host="0.0.0.0", port=5000, debug=True)