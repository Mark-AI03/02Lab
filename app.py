from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask import session, flash
from flask import request, render_template, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from flask import send_file
from io import BytesIO
from reportlab.pdfgen import canvas


app = Flask(__name__)
app.secret_key = "supersecretkey"  # for session encryption

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db" # tells Flask where the db is --> a file named app.db in the same folder
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False # a disabled feature to save memory

db = SQLAlchemy(app) # connects SQLALchemy db to our Flask app.


class User(db.Model):
	id = db.Column(db.Integer, primary_key=True)
	username = db.Column(db.String(80), unique=True, nullable=False)
	password_hash = db.Column(db.String(128), nullable=False)
	profile = db.relationship(
		"Profile",
		back_populates="user",
		uselist=False,
		cascade="all, delete-orphan",
	)

	def set_password(self, password):
		self.password_hash = generate_password_hash(password)

	def check_password(self, password):
		return check_password_hash(self.password_hash, password)


class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    firstname = db.Column(db.String(50))
    lastname = db.Column(db.String(50))
    age = db.Column(db.Integer)
    email = db.Column(db.String(120))
    dob = db.Column(db.String(20))
    work = db.Column(db.String(100))
    school = db.Column(db.String(100))
    user = db.relationship("User", back_populates="profile")

with app.app_context():
	db.create_all() # creates the database file and the tables if they don't exist yet

# =============================================================================================================================
# Routes
# =============================================================================================================================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # check if user already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return "Username already exists. Try another.", 400

        # create and save new user
        new_user = User(username=username)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("login"))

    # GET request → show registration form
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            session["user_id"] = user.id
            flash("Login successful!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password", "danger")

    return render_template("login.html")


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user = db.session.get(User, session["user_id"])
    if user is None:
        session.pop("user_id", None)
        return redirect(url_for("login"))

    if request.method == "POST":
        # capture form data
        firstname = request.form["firstname"]
        lastname = request.form["lastname"]
        age = request.form["age"]
        email = request.form["email"]
        dob = request.form["dob"]
        work = request.form["work"]
        school = request.form["school"]

        # create or update profile
        if user.profile:
            profile = user.profile
        else:
            profile = Profile(user_id=user.id)
            db.session.add(profile)

        profile.firstname = firstname
        profile.lastname = lastname
        profile.age = age
        profile.email = email
        profile.dob = dob
        profile.work = work
        profile.school = school

        db.session.commit()
        return "Profile saved successfully!"

    return render_template("dashboard.html", user=user)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


from flask import send_file
from io import BytesIO
from reportlab.pdfgen import canvas

@app.route("/search", methods=["GET", "POST"])
def search():
    if request.method == "POST":
        user_id = request.form["id"]
        firstname = request.form["firstname"]
        lastname = request.form["lastname"]

        profile = Profile.query.filter_by(id=user_id, firstname=firstname, lastname=lastname).first()

        if not profile:
            return "No matching record found.", 404

        # Generate PDF in memory
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer)
        pdf.setTitle("User Profile")

        pdf.drawString(100, 800, f"User ID: {profile.id}")
        pdf.drawString(100, 780, f"First Name: {profile.firstname}")
        pdf.drawString(100, 760, f"Last Name: {profile.lastname}")
        pdf.drawString(100, 740, f"Age: {profile.age}")
        pdf.drawString(100, 720, f"Email: {profile.email}")
        pdf.drawString(100, 700, f"Date of Birth: {profile.dob}")
        pdf.drawString(100, 680, f"Work: {profile.work}")
        pdf.drawString(100, 660, f"School: {profile.school}")

        pdf.save()
        buffer.seek(0)
        return send_file(buffer, as_attachment=True, download_name="profile.pdf", mimetype="application/pdf")

    return render_template("search.html")



@app.route("/")
def home():
    return redirect(url_for("register"))


@app.route("/manage-users", methods=["GET", "POST"])
def manage_users():
    users = []
    showing_users = False
    action = request.form.get("action")

    if request.method == "POST":
        if action == "display":
            users = User.query.all()
            showing_users = True
        elif action == "delete_user":
            user_id_raw = request.form.get("user_id")
            try:
                user_id = int(user_id_raw)
            except (TypeError, ValueError):
                user_id = None

            user = db.session.get(User, user_id) if user_id is not None else None
            if user:
                if session.get("user_id") == user.id:
                    session.pop("user_id", None)
                db.session.delete(user)
                db.session.commit()
                flash("User deleted successfully.", "success")
            else:
                flash("User not found.", "danger")
            users = User.query.all()
            showing_users = True
        elif action == "delete_all":
            Profile.query.delete(synchronize_session=False)
            User.query.delete(synchronize_session=False)
            session.clear()
            db.session.commit()
            flash("All users deleted.", "success")
            users = []
            showing_users = True

    return render_template("manage_users.html", users=users, showing_users=showing_users)

if __name__ == "__main__":
    app.run(debug=True)
