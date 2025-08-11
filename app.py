from flask import Flask, request, jsonify, render_template, redirect, url_for, session
from database import db
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "supersecretkey" 

# @app.route('/')
# def home():
#     return render_template('home.html')

@app.route('/home', methods=['GET', 'POST'])
def home():
    return render_template('home.html')

## sign up ku route uh (admin)------------------------------->
@app.route('/admin/signup', methods=['GET', 'POST'])
def admin_signup():
    if request.method == 'GET':
        return render_template('admin_signup.html')

    username = request.form.get("username")
    password = request.form.get("password")

    if not username or not password:
        return jsonify({"success": False, "message": "Username and password required"}), 400

    existing_admin = db.admins.find_one({"username": username})
    if existing_admin:
        return jsonify({"success": False, "message": "Admin already exists"}), 400

    hashed_password = generate_password_hash(password)  
    db.admins.insert_one({"username": username, "password": hashed_password})

    return jsonify({"success": True, "message": "Signup successful! Redirecting to login...", "redirect": url_for('admin_login')})


# **Admin Login**
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'GET':
        return render_template('admin_login.html')

    username = request.form.get("username")
    password = request.form.get("password")

    if not username or not password:
        return jsonify({"success": False, "message": "Username and password required"}), 400

    admin = db.admins.find_one({"username": username})

    if not admin or not check_password_hash(admin["password"], password):  # Verify hashed password
        return jsonify({"success": False, "message": "Invalid credentials"}), 400

    session["admin_logged_in"] = True
    return jsonify({"success": True, "message": "Login successful! Redirecting to dashboard...", "redirect": url_for('admin_dashboard')})


# **Admin Dashboard**
@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get("admin_logged_in"):
        return redirect(url_for('admin_login'))
    return render_template('admin_dashboard.html')

## Create time table -------------------------->
@app.route('/admin/create_timetable', methods=['POST'])

def create_timetable():
    if not session.get("admin_logged_in"):
        return redirect(url_for('admin_login'))

    # Collect data from the form
    days = request.form.get("days")
    start_time = request.form.get("start_time")
    end_time = request.form.get("end_time")
    break_time = request.form.get("break_time")
    lunch_time = request.form.get("lunch_time")
    total_subjects = int(request.form.get("total_subjects"))
    teacher_subjects = request.form.get("teacher_subjects").split(",")  # Split by comma
    hours_per_subject = int(request.form.get("hours_per_subject"))
    period_duration = int(request.form.get("period_duration"))

    # Save timetable data to MongoDB
    timetable_data = {
        "days": days,
        "start_time": start_time,
        "end_time": end_time,
        "break_time": break_time,
        "lunch_time": lunch_time,
        "total_subjects": total_subjects,
        "teacher_subjects": teacher_subjects,
        "hours_per_subject": hours_per_subject,
        "period_duration": period_duration
    }
    db.timetables.insert_one(timetable_data)

    return render_template('timetable.html', timetable=timetable_data)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    username = request.form.get("username")
    password = request.form.get("password")

    user = db.users.find_one({"username": username, "password": password})

    if not user:
        return jsonify({"success": False, "message": "Invalid credentials"}), 400

    # Redirect user to the timetable page
    return jsonify({"success": True, "message": "Login successful! Redirecting...", "redirect": url_for('timetable')})


@app.route('/view_timetable')
def view_timetable():
    if "username" not in session:
        return redirect(url_for("login"))

    timetable = db.timetables.find_one({}, sort=[('_id', -1)])  # Fetch latest timetable
    return render_template("timetable.html", timetable=timetable, role=session.get("role"))


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'GET':
        return render_template('signup.html')

    username = request.form.get("username")
    password = request.form.get("password")
    role = request.form.get("role")  # 'student' or 'teacher'

    if not username or not password or not role:
        return jsonify({"success": False, "message": "All fields are required"}), 400

    existing_user = db.users.find_one({"username": username})
    if existing_user:
        return jsonify({"success": False, "message": "User already exists"}), 400

    # Store as plain text (can be updated for password hashing)
    db.users.insert_one({"username": username, "password": password, "role": role})

    return jsonify({"success": True, "message": "Signup successful! Redirecting to login...", "redirect": url_for('login')})


@app.route('/timetable')
def timetable():
    if not session.get("user_logged_in"):
        return redirect(url_for('login'))

    # Fetch the latest timetable from MongoDB
    timetable_data = db.timetables.find_one({}, {"_id": 0})  # Get the first document

    if not timetable_data:
        return "No timetable available. Please contact the admin."

    return render_template('timetable.html', timetable=timetable_data)






# **Admin Logout**
@app.route('/admin/logout')
def admin_logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for('admin_login'))







if __name__ == '__main__':
    app.run(debug=True)
