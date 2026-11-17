from flask import Flask , render_template ,redirect ,request ,session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "trek_secret_key"

# connecting to database 
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///examinationManagement.db"

db = SQLAlchemy(app)

# creating models