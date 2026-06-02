from extensions import db
from datetime import datetime

# ADMIN
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    cnic = db.Column(db.String(20), unique=True)
    department = db.Column(db.String(100))
    email = db.Column(db.String(100))
    password = db.Column(db.String(200))

# TEACHER
class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    teacher_id = db.Column(db.String(50), unique=True)  # login ID
    
    name = db.Column(db.String(100))

    email = db.Column(db.String(100), unique=True)

    cnic = db.Column(db.String(20), unique=True)

    address = db.Column(db.String(200))
    subject = db.Column(db.String(100))
    degree = db.Column(db.String(100))
    blood = db.Column(db.String(10))
    gender = db.Column(db.String(20))
    city = db.Column(db.String(50))
    profile_pic = db.Column(db.String(200), default="https://www.bing.com/images/search?view=detailV2&ccid=1zIwY9hr&id=AA2F5260A56CEA5A4B919752A68878618CFAB9C0&thid=OIP.1zIwY9hrcRVit24BKtTZcAHaD6&mediaurl=https%3a%2f%2fimages.pexels.com%2fphotos%2f440731%2fpexels-photo-440731.jpeg%3fcs%3dsrgb%26dl%3dpexels-%c3%a1kos-szab%c3%b3-440731.jpg%26fm%3djpg&cdnurl=https%3a%2f%2fth.bing.com%2fth%2fid%2fR.d7323063d86b711562b76e012ad4d970%3frik%3dwLn6jGF4iKZSlw%26pid%3dImgRaw%26r%3d0&exph=2548&expw=4831&q=images&FORM=IRPRST&ck=54037BB073CE48EE1693DAA6A3032A5C&selectedIndex=30&itb=0")
    password = db.Column(db.String(200))

# STUDENT
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(db.String(50), unique=True)
    name = db.Column(db.String(100))

    cnic = db.Column(db.String(20))
    email = db.Column(db.String(100))
    gender = db.Column(db.String(20))
    city = db.Column(db.String(50))

    class_name = db.Column(db.String(100))
    image = db.Column(db.String(200))  # profile image

    course = db.Column(db.String(100))  # ✅ renamed from class
    password = db.Column(db.String(200))
    role = db.Column(db.String(10), default="student")

# COURSE
class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    code = db.Column(db.String(50))

# CLASS
class Class(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))

# SESSION
class Session(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer)
    class_name = db.Column(db.String(100))
    course_name = db.Column(db.String(100))
    token = db.Column(db.String(200))
    start_time = db.Column(db.Integer)
    end_time = db.Column(db.Integer)

# ATTENDANCE
class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer)
    session_id = db.Column(db.Integer)
    status = db.Column(db.Enum("present", "absent", "late"), default="present")
    timestamp = db.Column( db.DateTime, default=datetime.utcnow )
    course = db.Column(db.String(100)) 

#ASSIGNMENT
class Assignment(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    teacher_id = db.Column(db.Integer, db.ForeignKey("teacher.id"))
    
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"))
    class_id = db.Column(db.Integer, db.ForeignKey("class.id"))
    
#ATTENDANCESESSION
# ATTENDANCE SESSION TABLE
class AttendanceSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    class_id = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)


# ATTENDANCE TABLE (FIXED)
class Attendence(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(db.Integer, db.ForeignKey("student.id"))
    session_id = db.Column(db.Integer, db.ForeignKey("attendance_session.id"))

    status = db.Column(db.String(20))  # Present / Absent / Late
    course = db.Column(db.String(100))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)


# ASSIGNED COURSE (FIXED)
class AssignedCourse(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    teacher_id = db.Column(db.Integer)
    teacher_name = db.Column(db.String(100))
    course_name = db.Column(db.String(100))
    class_name = db.Column(db.String(100))
