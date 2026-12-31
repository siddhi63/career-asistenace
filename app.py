import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-key")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///career_assistant.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    assessments = db.relationship("Assessment", backref="user", lazy=True)

class Assessment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    education = db.Column(db.String(100), nullable=False)
    interest = db.Column(db.String(100), nullable=False)
    skills = db.Column(db.String(300), nullable=False)
    experience = db.Column(db.String(100), nullable=False)
    recommendation = db.Column(db.String(500), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

def career_recommendation(interest, skills, education):
    mapping = {
        "technology": ("Software Developer / Full-Stack Developer",
            "Build a portfolio with 2–3 deployed projects. Strengthen programming fundamentals, databases, APIs, Git and problem-solving. Suggested path: Python or JavaScript → backend framework → SQL → deployment."),
        "data": ("Data Analyst",
            "Learn Advanced Excel, SQL, Python (Pandas/NumPy), data visualization and Power BI. Create dashboards and case studies using real datasets."),
        "design": ("UI/UX Designer",
            "Practice user research, wireframing, Figma, accessibility and design systems. Publish 3 detailed case studies explaining your design decisions."),
        "business": ("Business / Marketing Analyst",
            "Develop Excel, presentation, communication, market research and basic analytics skills. Build sample reports and campaign or business case studies."),
        "teaching": ("Technology Trainer / Instructional Designer",
            "Build subject expertise, lesson plans, practical exercises and demo sessions. Create a small course portfolio with learner outcomes.")
    }
    role, plan = mapping.get(interest, mapping["technology"])
    skill_text = skills.strip() or "your current skills"
    return f"Recommended direction: {role}. Based on your education ({education}) and skills ({skill_text}). {plan}"

@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter all details. Password must be at least 8 characters.", "danger")
            return render_template("register.html")
        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "danger")
            return render_template("register.html")
        user = User(name=name, email=email, password_hash=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        session["user_id"] = user.id
        session["user_name"] = user.name
        flash("Account created successfully. Welcome!", "success")
        return redirect(url_for("dashboard"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            session.clear()
            session["user_id"] = user.id
            session["user_name"] = user.name
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("home"))

@app.route("/dashboard")
@login_required
def dashboard():
    user = User.query.get_or_404(session["user_id"])
    assessments = Assessment.query.filter_by(user_id=user.id).order_by(Assessment.created_at.desc()).all()
    return render_template("dashboard.html", user=user, assessments=assessments)

@app.route("/assessment", methods=["GET", "POST"])
@login_required
def assessment():
    if request.method == "POST":
        education = request.form.get("education", "").strip()
        interest = request.form.get("interest", "").strip()
        skills = request.form.get("skills", "").strip()
        experience = request.form.get("experience", "").strip()
        if not all([education, interest, skills, experience]):
            flash("Please complete every field.", "danger")
            return render_template("assessment.html")
        recommendation = career_recommendation(interest, skills, education)
        record = Assessment(user_id=session["user_id"], education=education, interest=interest,
                            skills=skills, experience=experience, recommendation=recommendation)
        db.session.add(record)
        db.session.commit()
        return redirect(url_for("result", assessment_id=record.id))
    return render_template("assessment.html")

@app.route("/result/<int:assessment_id>")
@login_required
def result(assessment_id):
    record = Assessment.query.filter_by(id=assessment_id, user_id=session["user_id"]).first_or_404()
    return render_template("result.html", record=record)

@app.route("/roadmap")
@login_required
def roadmap():
    return render_template("roadmap.html")

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
