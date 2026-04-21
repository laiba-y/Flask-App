from flask_talisman import Talisman
from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_wtf import CSRFProtect
from datetime import datetime
from forms import RecordForm
import bleach

# -------------------- APP SETUP --------------------
app = Flask(__name__)

app.secret_key = "laiba"  # for lab (use env var in production)

app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///firstapp.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['WTF_CSRF_TIME_LIMIT'] = None

# Secure session cookies
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
csrf = CSRFProtect(app)

# -------------------- MODELS --------------------
class FirstApp(db.Model):
    sno = db.Column(db.Integer, primary_key=True)
    fname = db.Column(db.String(100), nullable=False)
    lname = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(200), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# -------------------- ROUTES --------------------

# 🔁 ROOT → REDIRECT
@app.route("/")
def home():
    if 'user' in session:
        return redirect('/dashboard')
    return redirect('/login')


# 🔐 LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():

    if 'user' in session:
        return redirect('/dashboard')

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        # ✅ check hashed password
        if user and bcrypt.check_password_hash(user.password, password):
            session['user'] = username
            session.permanent = True
            return redirect('/dashboard')
        else:
            return "Invalid credentials"

    return render_template('login.html')


# 📝 REGISTER
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # check if user already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return "User already exists"

        # 🔐 hash password
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

        new_user = User(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')


# 🏠 DASHBOARD (CRUD)
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    if 'user' not in session:
        return redirect('/login')

    form = RecordForm()

    if form.validate_on_submit():
        raw_fname = form.fname.data.strip()
        raw_lname = form.lname.data.strip()
        raw_email = form.email.data.strip().lower()

        fname = bleach.clean(raw_fname, tags=[], strip=True)
        lname = bleach.clean(raw_lname, tags=[], strip=True)
        email = bleach.clean(raw_email, tags=[], strip=True)

        new_record = FirstApp(fname=fname, lname=lname, email=email)
        db.session.add(new_record)
        db.session.commit()

        return redirect("/dashboard")

    allpeople = FirstApp.query.all()
    return render_template("index.html", allpeople=allpeople, form=form)


# 🗑 DELETE
@app.route("/delete/<int:sno>")
def delete(sno):

    if 'user' not in session:
        return redirect('/login')

    record = FirstApp.query.filter_by(sno=sno).first()
    db.session.delete(record)
    db.session.commit()

    return redirect("/dashboard")


# ✏️ UPDATE
@app.route("/update/<int:sno>", methods=["GET", "POST"])
def update(sno):

    if 'user' not in session:
        return redirect('/login')

    people = FirstApp.query.filter_by(sno=sno).first()

    if request.method == "POST":
        people.fname = request.form.get("fname")
        people.lname = request.form.get("lname")
        people.email = request.form.get("email")

        db.session.commit()
        return redirect("/dashboard")

    return render_template("update.html", people=people)


# 🚪 LOGOUT
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')


# ❌ TEST ERROR
@app.route('/test-error')
def test_error():
    return 1/0


# ⚠️ ERROR HANDLING
@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template("500.html"), 500


# -------------------- RUN --------------------
if __name__ == "__main__":
    app.run(debug=True)
    Talisman(app, force_https=False)