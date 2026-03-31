from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.sql import func
from sqlalchemy import func as sa_func
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime
import google.generativeai as genai

app = Flask(__name__)
app.secret_key = "password"

# ================= DATABASE =================
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+mysqlconnector://root:root@localhost/fitness_tracker"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ================= MODELS =================
class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True)
    email = db.Column(db.String(120), unique=True)
    password_hash = db.Column(db.String(255))
    role = db.Column(db.String(20), default="user")

class Workout(db.Model):
    __tablename__ = "workouts"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    workout_date = db.Column(db.Date)
    activity_type = db.Column(db.String(50))
    duration_minutes = db.Column(db.Integer)
    calories = db.Column(db.Integer)
    notes = db.Column(db.Text)

with app.app_context():
    db.create_all()

# ================= DECORATORS =================
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get("role") != "admin":
            return redirect(url_for("home"))
        return f(*args, **kwargs)
    return decorated

# ================= AUTH =================
@app.route("/")
@login_required
def home():
    user_id = session["user_id"]
    total_workouts = Workout.query.filter_by(user_id=user_id).count()
    total_calories = db.session.query(sa_func.sum(Workout.calories)).filter_by(user_id=user_id).scalar() or 0
    total_minutes  = db.session.query(sa_func.sum(Workout.duration_minutes)).filter_by(user_id=user_id).scalar() or 0
    recent_workouts = Workout.query.filter_by(user_id=user_id).order_by(Workout.workout_date.desc()).limit(5).all()
    return render_template("home.html",
        total_workouts=total_workouts,
        total_calories=total_calories,
        total_minutes=total_minutes,
        recent_workouts=recent_workouts
    )

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        user = User(
            username=request.form["username"],
            email=request.form["email"],
            password_hash=generate_password_hash(request.form["password"])
        )
        db.session.add(user)
        db.session.commit()
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form["username"]).first()
        if user and check_password_hash(user.password_hash, request.form["password"]):
            session["user_id"] = user.id
            session["username"] = user.username
            session["role"] = user.role
            return redirect(url_for("home"))
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))

# ================= WORKOUT =================
@app.route("/workouts/new", methods=["GET", "POST"])
@login_required
def add_workout():
    if request.method == "POST":
        workout = Workout(
            user_id=session["user_id"],
            workout_date=datetime.strptime(request.form["workout_date"], "%Y-%m-%d"),
            activity_type=request.form["activity_type"],
            duration_minutes=request.form["duration"],
            calories=request.form["calories"],
            notes=request.form["notes"]
        )
        db.session.add(workout)
        db.session.commit()
        return redirect(url_for("list_workouts"))
    today = datetime.today().strftime("%Y-%m-%d")
    return render_template("workout_new.html", today=today)
@app.route("/workouts")
@login_required
def list_workouts():
    workouts = Workout.query.filter_by(user_id=session["user_id"]).all()
    return render_template("workouts.html", workouts=workouts)

# ================= STATS =================
@app.route("/stats")
@login_required
def stats():
    user_id = session["user_id"]

    total_workouts = Workout.query.filter_by(user_id=user_id).count()
    total_minutes = db.session.query(sa_func.sum(Workout.duration_minutes)).filter_by(user_id=user_id).scalar() or 0
    total_calories = db.session.query(sa_func.sum(Workout.calories)).filter_by(user_id=user_id).scalar() or 0

    return render_template(
        "stats.html",
        total_workouts=total_workouts,
        total_minutes=total_minutes,
        total_calories=total_calories,
        labels=[],
        data=[],
        activity_labels=[],
        activity_data=[]
    )

# ================= 🤖 GEMINI AI =================
genai.configure(api_key="AIzaSyAja6X-Lf0yoIlgU4V9qpNgPBeNieHJad8")  # 🔑 Paste your key here

model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    system_instruction="""
        You are a professional fitness coach AI assistant.
        Give clear, short, and motivating fitness advice.
        When you have the user's workout stats, use them to personalize your answer.
    """
)

@app.route("/chatbot")
@login_required
def chatbot_page():
    return render_template("chatbot.html")

@app.route("/chatbot/ask", methods=["POST"])
@login_required
def chatbot_ask():
    message = request.json.get("message")

    # Get user's workout stats for personalized advice
    user_id = session["user_id"]
    total_workouts = Workout.query.filter_by(user_id=user_id).count()
    total_calories = db.session.query(sa_func.sum(Workout.calories)).filter_by(user_id=user_id).scalar() or 0
    total_minutes = db.session.query(sa_func.sum(Workout.duration_minutes)).filter_by(user_id=user_id).scalar() or 0

    prompt = f"""
    User's current fitness stats:
    - Total workouts logged: {total_workouts}
    - Total calories burned: {total_calories}
    - Total minutes exercised: {total_minutes}

    User's question: {message}
    """

    try:
        response = model.generate_content(prompt)
        answer = response.text
    except Exception as e:
        print("Gemini ERROR:", e)
        answer = "AI error. Please try again later."

    return jsonify({"response": answer})

# ================= ADMIN =================
@app.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    users = User.query.all()
    workouts = Workout.query.all()
    return render_template("admin_dashboard.html", users=users, workouts=workouts)

# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)