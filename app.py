from flask import Flask , render_template ,redirect ,request ,session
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
    course_id = db.Column(db.Integer, nullable=False, primary_key=True)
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




class ExaminationSlot(db.Model):
    __tablename__ = "EXAMINATION_SLOTS"
    slot_id = db.Column(db.Integer, primary_key=True, autoincrement=True, nullable=False)
    examination_id = db.Column(db.Integer, db.ForeignKey("EXAM_SCHEDULES.exam_id"), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("USERS.id"),nullable=False)
    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    location = db.Column(db.String(100), nullable=True)
    remarks = db.Column(db.String(200), nullable=True)


class ExaminationRubricCriteria(db.Model):
    __tablename__ = "EXAMINATION_RUBRIC_CRITERIA"
    rubric_id = db.Column(db.Integer, primary_key=True, autoincrement=True, nullable=False)
    examination_id = db.Column(db.Integer, db.ForeignKey("EXAM_SCHEDULES.exam_id"), nullable=False)
    criteria_name = db.Column(db.String(100), nullable=False)
    maximum_marks = db.Column(db.Integer, nullable=False)
    weightage = db.Column(db.Float, nullable=False)  # Weightage in percentage
    description = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), nullable=False)  # Active / Inactive




# homepage route
@app.route("/")
def base():
    return render_template("base.html")


#register route 
@app.route("/register/", methods =["GET","POST"])
def register():
    if request.method == "POST" :
        id = request.form["id"]
        name = request.form["name"]
        department = request.form["department"]
        email = request.form["email"]
        phone = request.form["phone"]
        role = request.form["role"]
        password = request.form["password"]
        

        if role =="Examiner" or role =="Student" :
            status = "pending"
        else :
            status ="approve"
            
        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            return "Email already registered!" 
    
        new_user = User(
            id = id ,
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
        return redirect("/login/")
    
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
                    return redirect("/adminDdashboard")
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

@app.route("/adminDashboard/")
def adminDashboard():
    if (session.get("role") != "admin" ):
        return "Cann't Access UnAuthorized !"
    return render_template("adminDashboard.html") 

@app.route("/examinerDashboard/")
def examinerDashboard():
    if (session.get("role") != "examiner" ):
        return "Cann't Access UnAuthorized !"
    return render_template("examinerDashboard.html")  

@app.route("/studentDashboard/")
def studentDashboard():
    if (session.get("role") != "student" ):
        return "Cann't Access UnAuthorized !"
    return render_template("studentDashboard.html")

@app.route("/examBooking")
def examBooking():
    return render_template("examBooking.html")

@app.route("/examSchedule")
def examSchedule():
    return render_template("examSchedule.html")

@app.route("/examResult")
def examResult():
    return render_template("examResult.html")

@app.route("/examinerProfile")
def examinerProfile():
    return render_template("examinerProfile.html")

@app.route("/examinationRubricCriteria")
def examinationRubricCriteria():
    return render_template("examinationRubricCriteria.html")



@app.route("/courseRegistration", methods=["GET", "POST"])
def course_registration():

    if request.method == "POST":
        course_id = request.form.get("course_id")
        course_name = request.form.get("course_name")
        course_description = request.form.get("description")
        credits = request.form.get("credits")
        status = request.form.get("status")

    #     # Validate the data and save it to the database.

    return render_template("courseRegistration.html")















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
























