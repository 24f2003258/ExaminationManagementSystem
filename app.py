from flask import Flask , render_template ,redirect ,request ,session,flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "exam_secret_key"

# connecting to database 
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///examinationManagement.db"

db = SQLAlchemy(app)

# creating models


class User(db.Model):
    __tablename__ ="USERS"
    id = db.Column(db.Integer , primary_key = True,autoincrement=True,nullable = False)
    name  = db.Column(db.String(50) , nullable = False)
    department = db.Column(db.String(50), nullable = False)
    email = db.Column(db.String(50), nullable =False)
    phone = db.Column (db.String(12),nullable = False )
    role = db.Column(db.String(10), nullable = False )
    password = db.Column (db.String(50), nullable = False)
    status = db.Column(db.String(20),nullable =False )
    is_blacklisted = db.Column(db.Boolean , default = False )



class course(db.Model):
    __tablename__ = "COURSES"
    course_id = db.Column(db.Integer, autoincrement=True, nullable=False, primary_key=True)
    course_code = db.Column(db.String(20), nullable=False, unique=True)
    course_name = db.Column(db.String(100), nullable=False)
    course_description = db.Column(db.String(200), nullable=True)
    credits = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False)  # Active / Inactive



class examSchedule(db.Model):
    __tablename__ = "EXAM_SCHEDULES"
    exam_id = db.Column(db.Integer, primary_key=True,autoincrement=True, nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("COURSES.course_id"), nullable=False)
    examination_name = db.Column(db.String(100), nullable=False)
    examination_type = db.Column(db.String(50), nullable=False)
    duration = db.Column(db.Integer, nullable=False)  # Duration in minutes
    maximum_marks = db.Column(db.Integer, nullable=False)
    slot_creation_start_date = db.Column(db.Date, nullable=False)
    slot_creation_end_date = db.Column(db.Date, nullable=False)
    slot_booking_start_date = db.Column(db.Date, nullable=False)
    slot_booking_end_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False) 




class examinationSlot(db.Model):
    __tablename__ = "EXAMINATION_SLOTS"
    slot_id = db.Column(db.Integer, primary_key=True, autoincrement=True, nullable=False)
    examination_id = db.Column(db.Integer, db.ForeignKey("EXAM_SCHEDULES.exam_id"), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("USERS.id"),nullable=False)
    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    location = db.Column(db.String(100), nullable=True)
    remarks = db.Column(db.String(200), nullable=True)
    maximum_students_capacity = db.Column(db.Integer, nullable=False)  # Default maximum students per slot
    available_seats = db.Column(db.Integer, nullable=False)  # Available seats for the slot

# class ExamBooking(db.Model):
#     __tablename__ = "EXAM_BOOKINGS"

#     booking_id = db.Column(db.Integer, primary_key=True, autoincrement=True)

#     slot_id = db.Column(
#         db.Integer,
#         db.ForeignKey("EXAMination_SLOTS.slot_id"),
#         nullable=False
#     )

#     id = db.Column(db.Integer, nullable=False)

#     booking_date = db.Column(db.DateTime, default=datetime.now)

#     status = db.Column(db.String(20), default="Booked")

class examinationRubricCriteria(db.Model):
    __tablename__ = "EXAMINATION_RUBRIC_CRITERIA"
    rubric_id = db.Column(db.Integer, primary_key=True, autoincrement=True, nullable=False)
    examination_id = db.Column(db.Integer, db.ForeignKey("EXAM_SCHEDULES.exam_id"), nullable=False)
    criteria_name = db.Column(db.String(100), nullable=False)
    maximum_marks = db.Column(db.Integer, nullable=False)
    passing_marks = db.Column(db.Integer, nullable=False)
    weightage = db.Column(db.Float, nullable=False)  # Weightage in percentage
    description_formula = db.Column(db.String(200), nullable=False)
   





# homepage route
@app.route("/")
def base():
    return render_template("base.html")


#register route 
@app.route("/register/", methods =["GET","POST"])
def register():
    if request.method == "POST" :
        name = request.form["name"]
        department = request.form["department"]
        email = request.form["email"]
        phone = request.form["phone"]
        role = request.form["role"]
        password = request.form["password"]
        

        if role =="Examiner":
            status = "approve"
        else :
            status ="approve"
            
        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            return "Email already registered! " 
    
        new_user = User(
           
            name = name ,
            department = department ,
            email =  email ,
            phone = phone ,
            role = role ,
            password = password , 
            status = status ,
            is_blacklisted = False)
        
        db.session.add(new_user)
        db.session.commit()
        return f"Registered Successfully! , Your id is {new_user.id},Please login to continue."
    return render_template("register.html")


# LOGIN PAGE
@app.route("/login/" ,methods =["GET","POST"] )
def login():
    if request.method == "POST" :
        email = request.form["email"]
        password = request.form["password"]
        #role =request.form["role"]

        selected_user = User.query.filter_by(email = email).first()
        
        if selected_user is not None :
            if selected_user.password == password  :
                session["id"] = selected_user.id
                session["role"] = selected_user.role
                session["name"] = selected_user.name
                if(selected_user.role == "admin"):
                    return redirect("/adminDashboard")
                elif(selected_user.role == "examiner"):
                    return redirect("/examinerDashboard/")
                elif(selected_user.role == "student"):
                    return redirect("/studentDashboard/")
                else:
                    return "Invalid role"
        
            
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login/")



# @app.route("/blacklistedExaminer/")
# def blacklistedExaminer():
#     blacklistedStaffs = User.query.filter_by(role = "examiner",is_blacklisted =True)
#     return render_template("viewAllUsers.html",all_users = blacklistedStaffs )

# @app.route("/blacklistedUser/")
# def blacklistedUsers():
#     blacklistedUsers = User.query.filter_by(role = "user",is_blacklisted =True)
#     return render_template("viewAllUsers.html",
#     all_users = blacklistedUsers )

# @app.route("/blacklistedStaff/<int:user_id>")
# def blacklistedStaff1(user_id):
#     select_user = User.query.filter_by(user_id = user_id ).first()
#     if (select_user.is_blacklisted == False ):
#         select_user.is_blacklisted = True 
#         db.session.commit()
#     return redirect("/viewAllUsers")



@app.route("/adminDashboard/")
def adminDashboard():
    if (session.get("role") != "admin" ):
        return "Cann't Access UnAuthorized !"
    return render_template("adminDashboard.html") 

@app.route("/examinerDashboard/")
def examinerDashboard():
    if (session.get("role") != "examiner" ):
        return "Cann't Access UnAuthorized !"
    return render_template("examinerDashboard.html",username=session.get("name"),)  

@app.route("/studentDashboard/")
def studentDashboard():
    if (session.get("role") != "student" ):
        return "Cann't Access UnAuthorized !"
    return render_template("studentDashboard.html",username=session.get("name"))

@app.route("/examBooking")
def examBooking():
    return render_template("examBooking.html")

@app.route("/addExam", methods=["GET", "POST"])
def addExam():

    if request.method == "GET":
        courses = course.query.all()

        return render_template(
            "examSchedule.html",
            courses=courses
        )

    
    
    if request.method == "POST" :
        
        course_id = request.form.get("course_id")
        examination_name = request.form.get("examination_name")
        examination_type = request.form.get("examination_type")
        duration = request.form.get("duration")
        maximum_marks = request.form.get("maximum_marks")
        slot_creation_start_date = datetime.strptime(
            request.form.get("slot_creation_start_date"), "%Y-%m-%d"
        ).date()

        slot_creation_end_date = datetime.strptime(
            request.form.get("slot_creation_end_date"), "%Y-%m-%d"
        ).date()

        slot_booking_start_date = datetime.strptime(
            request.form.get("slot_booking_start_date"), "%Y-%m-%d"
        ).date()

        slot_booking_end_date = datetime.strptime(
            request.form.get("slot_booking_end_date"), "%Y-%m-%d"
        ).date()


        status = request.form.get("status")
        
        
        new_exam_add = examSchedule(
            
            course_id = course_id,
            examination_name = examination_name,
            examination_type = examination_type,
            duration = duration,
            maximum_marks = maximum_marks,
            slot_creation_start_date = slot_creation_start_date,
            slot_creation_end_date = slot_creation_end_date,
            slot_booking_start_date = slot_booking_start_date,
            slot_booking_end_date = slot_booking_end_date,
            status = status
        )
        
        db.session.add(new_exam_add)
        db.session.commit()
        return redirect("/viewExams")
  
            


@app.route("/examResult")
def examResult():
    return render_template("examResult.html")

@app.route("/examinerProfile")
def examinerProfile():
    return render_template("examinerProfile.html")


@app.route("/addRubricCriteria", methods=["GET", "POST"])
def addRubricCriteria():

    exams = examSchedule.query.all()

    if request.method == "POST":

        examination_id = request.form.get("examination_id")
        criteria_name = request.form.get("criteria_name")
        maximum_marks = request.form.get("maximum_marks")
        passing_marks = request.form.get("passing_marks")
        weightage = request.form.get("weightage")
        description_formula = request.form.get("description_formula")

        new_criteria = examinationRubricCriteria(
            examination_id=int(examination_id),
            criteria_name=criteria_name,
            maximum_marks=int(maximum_marks),
            passing_marks=int(passing_marks),
            weightage=float(weightage),
            description_formula= str(description_formula)
        )

        db.session.add(new_criteria)
        db.session.commit()

        return redirect("/viewRubricCriteria")

    return render_template(
        "addRubricCriteria.html",
        exams=exams
    )


@app.route("/viewRubricCriteria")
def viewRubricCriteria():

    criteria = examinationRubricCriteria.query.all()

    return render_template(
        "viewExamRubric.html",
        criteria=criteria
    )

@app.route("/examSlot", methods=["GET", "POST"])
def examSlot():
    if request.method == "GET":
        exams = examSchedule.query.all()
        examiners = User.query.filter_by(role="examiner").all()
        return render_template("examSlot.html", exams=exams, examiners=examiners)
    if request.method == "POST":
        exam_id = request.form.get("exam_id")
        examiner_id = request.form.get("examiner_id")
        date = datetime.strptime(request.form.get("date"), "%Y-%m-%d").date()
        start_time = datetime.strptime(request.form.get("start_time"), "%H:%M").time()
        end_time = datetime.strptime(request.form.get("end_time"), "%H:%M").time()
        location = request.form.get("location")
        remarks = request.form.get("remarks")
        maximum_students_capacity =request.form.get("max_capacity")
        available_seats = request.form.get("available_seats")

        new_exam_slot = examinationSlot(
            exam_id=exam_id,
            examiner_id=examiner_id,
            date=date,
            start_time=start_time,
            end_time=end_time,
            location=location,
            remarks=remarks,
            maximum_students_capacity = maximum_students_capacity,
            available_seats = available_seats
        )
        db.session.add(new_exam_slot)
        db.session.commit()
        return redirect("/viewExamSlot")

@app.route("/courseRegistration", methods=["GET", "POST"])
def course_registration():

    if request.method == "POST":
        course_code = request.form.get("course_code")
        course_name = request.form.get("course_name")
        course_description = request.form.get("description")
        credits = request.form.get("credits")
        status = request.form.get("status")

        new_course = course(
            course_code=course_code,
            course_name=course_name,
            course_description=course_description,
            credits=credits,
            status=status
        )   
        db.session.add(new_course)
        db.session.commit()
        return redirect("/viewCourses")

    return render_template("courseRegistration.html")

@app.route("/viewCourses")
def view_courses():
    courses = course.query.all()
    return render_template("viewCourses.html", courses=courses)

@app.route("/viewCoursesStudents")
def view_courses_students():
    courses = course.query.all()
    return render_template("viewCourseStudent.html", courses=courses)

@app.route("/viewExams")
def viewExams():
    exams = examSchedule.query.all()
    return render_template("viewExams.html", exams=exams)

@app.route("/viewExaminationRubricCriteria")
def viewExaminationRubricCriteria():
    rubric_criteria = examinationRubricCriteria.query.all()

    return render_template("viewExaminationRubricCriteria.html", rubric_criteria=rubric_criteria)   

@app.route("/viewExamSlot")
def viewExaminationSlots():
    slots = examinationSlot.query.all()
    return render_template("viewExamSlot.html", slots=slots)

@app.route("/viewExaminersByAdmin")
def viewExaminersByAdmin():
    examiners = User.query.filter_by(role="examiner").all()
    return render_template("viewExaminers.html", examiners=examiners)

@app.route("/viewStudentsByAdmin")
def viewStudentsByAdmin():
    students = User.query.filter_by(role="student").all()
    return render_template("viewStudents.html", students=students)


# @app.route("/examinerProfile/<int : id>", method ="GET" )
# def viewExaminerProfile():
#     examiner = User.query.get("id")
#     if examiner is None or examiner.role != "examiner":
#         return "Examiner not found", 404
#     return render_template("examinerProfile.html", examiner=examiner)


@app.route("/editCourses/<int:id>", methods=["GET", "POST"])
def edit_courses(id):

    courseEdit = course.query.filter_by(course_id = id).first()

    if request.method == "POST":
        courseEdit.course_code = request.form["course_code"]
        courseEdit.course_name = request.form["course_name"]
        courseEdit.course_description = request.form["description"]
        courseEdit.credits = request.form["credits"]
        courseEdit.status = request.form["status"]
        db.session.commit()
        return redirect("/viewCourses")
    return render_template("editCourses.html",course = courseEdit)


@app.route("/deleteCourses/<int:id>")
def delete_courses(id):
    course_to_delete = course.query.filter_by(course_id=id).first()
    
    if course_to_delete:
        db.session.delete(course_to_delete)
        db.session.commit()
        
    return redirect("/viewCourses")

@app.route("/editExamSlot/<int:id>", methods=["GET", "POST"])
def edit_exam_slot(id):
    slotEdit = examinationSlot.query.filter_by(slot_id=id).first()

    if request.method == "GET":
        exams = examSchedule.query.all()
        examiners = User.query.filter_by(role="examiner").all()
        return render_template("editExamSlot.html", slot=slotEdit, exams=exams, examiners=examiners)

    if request.method == "POST":
        slotEdit.examination_id = request.form.get("examination_id")
        slotEdit.examiner_id = request.form.get("examiner_id")
        slotEdit.date = datetime.strptime(request.form.get("date"), "%Y-%m-%d").date()
        
        # Fixed: Using fromisoformat to safely handle times with or without seconds
        slotEdit.start_time = datetime.time.fromisoformat(request.form.get("start_time"))
        slotEdit.end_time = datetime.time.fromisoformat(request.form.get("end_time"))
        
        slotEdit.maximum_students_capacity = request.form.get("maximum_students_capacity")
        slotEdit.available_seats = request.form.get("available_seats")
        slotEdit.status = request.form.get("status")
        slotEdit.remarks = request.form.get("remarks")
        slotEdit.location = request.form.get("location")

        db.session.commit()
        return redirect("/viewExamSlot")


@app.route("/deleteExamSlot/<int:id>")
def delete_exam_slot(id):
    slot_to_delete = examinationSlot.query.filter_by(slot_id=id).first()
    
    if slot_to_delete:
        db.session.delete(slot_to_delete)
        db.session.commit()
        
    return redirect("/viewExamSlot")


@app.route("/editExam/<int:id>", methods=["GET", "POST"])
def edit_exam(id):
    examEdit = examSchedule.query.filter_by(exam_id=id).first()
    
    if examEdit is None:
        return "Exam not found", 404

    if request.method == "GET":
        courses = course.query.all()
        return render_template("editExam.html", exam=examEdit, courses=courses)

    if request.method == "POST":
        examEdit.course_id = request.form.get("course_id")
        examEdit.examination_name = request.form.get("examination_name")
        examEdit.examination_type = request.form.get("examination_type")
        examEdit.duration = request.form.get("duration")
        examEdit.maximum_marks = request.form.get("maximum_marks")
        
        examEdit.slot_creation_start_date = datetime.strptime(
            request.form.get("slot_creation_start_date"), "%Y-%m-%d"
        ).date()
        examEdit.slot_creation_end_date = datetime.strptime(
            request.form.get("slot_creation_end_date"), "%Y-%m-%d"
        ).date()
        examEdit.slot_booking_start_date = datetime.strptime(
            request.form.get("slot_booking_start_date"), "%Y-%m-%d"
        ).date()
        examEdit.slot_booking_end_date = datetime.strptime(
            request.form.get("slot_booking_end_date"), "%Y-%m-%d"
        ).date()
        
        examEdit.status = request.form.get("status")

        db.session.commit()
        return redirect("/viewExams")

@app.route("/deleteExam/<int:id>")
def delete_exam(id):
    exam_to_delete = examSchedule.query.filter_by(exam_id=id).first()
    if exam_to_delete:
        db.session.delete(exam_to_delete)
        db.session.commit()
    return redirect("/viewExams")




















@app.errorhandler(403)
def forbidden(error):
    return "Access denied: you do not have permission for this action.", 403






















# Creating admin 
with app.app_context():
    db.create_all()
    admin = User.query.filter_by(role ="admin").first()
    if admin is None:
        new_admin = User(
            id = 123,
            name = "admin" ,
            department ="Administration" ,
            email = "admin@gmail.com",
            phone = "1234567890", 
            role ="admin",
            password = "admin123" ,
            status = "approved",
            is_blacklisted = False )
    
        db.session.add(new_admin)
        db.session.commit()


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)



























