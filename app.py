# ============================================================
# app.py
# PURPOSE: Flask web app connecting registration
#          and attendance system
#
# ROUTES:
# /           → Home page
# /register   → Student registration
# /attendance → Take attendance
# ============================================================

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

from flask import Flask, render_template, request, redirect, url_for, send_file, flash
from werkzeug.utils import secure_filename
import json

from utils import load_database, save_database
from register import register_student
from recognize import take_attendance

# ============================================================
# FLASK APP SETUP
# ============================================================
app = Flask(__name__)
app.secret_key = "attendance_system_2026"  # needed for flash messages

# ============================================================
# UPLOAD SETTINGS
# ============================================================
UPLOAD_FOLDER    = "static/uploads"
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ============================================================
# HELPER FUNCTION
# ============================================================
def allowed_file(filename):
    # --------------------------------------------------------
    # PURPOSE: Check if uploaded file is an image
    # Only allow jpg, jpeg, png files
    # --------------------------------------------------------
    return "." in filename and \
           filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS












# ============================================================
# ROUTE 1 — Home Page
# ============================================================
@app.route("/")
def home():
    # --------------------------------------------------------
    # PURPOSE: Show home page with two options
    # 1. Register Student
    # 2. Take Attendance
    # --------------------------------------------------------
    data = load_database()
    total_students = len(data["students"])

    return render_template(
        "index.html",
        total_students=total_students
    )












# ============================================================
# ROUTE 2 — Register Student
# ============================================================
@app.route("/register", methods=["GET", "POST"])
def register():
    # --------------------------------------------------------
    # PURPOSE: Handle student registration
    #
    # GET  → just show the registration form
    # POST → process the form data (name, roll_no, photos)
    #
    # WHY TWO METHODS?
    # GET  = browser asking "give me the form"
    # POST = browser saying "here is the filled form"
    # --------------------------------------------------------

    if request.method == "POST":

        # STEP 1 — Get form data
        name    = request.form.get("name")
        roll_no = request.form.get("roll_no")
        photos  = request.files.getlist("photos")  # multiple photos!

        # STEP 2 — Validate form data
        if not name or not roll_no:
            flash("❌ Name and Roll No are required!", "error")
            return redirect(url_for("register"))

        if len(photos) == 0:
            flash("❌ Please upload at least one photo!", "error")
            return redirect(url_for("register"))

        # STEP 3 — Save uploaded photos temporarily
        saved_paths = []
        for photo in photos:
            if photo and allowed_file(photo.filename):
                # filename = secure_filename(f"{roll_no}_{photo.filename}")
                # path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                # photo.save(path)
                # saved_paths.append(path)
                
                student_folder = os.path.join("dataset", roll_no)
                os.makedirs(student_folder, exist_ok=True)
                filename = secure_filename(photo.filename)
                path = os.path.join(student_folder, filename)
                photo.save(path)
                saved_paths.append(path)

        if len(saved_paths) == 0:
            flash("❌ No valid photos uploaded!", "error")
            return redirect(url_for("register"))

        # STEP 4 — Register student
        try:
            register_student(name, roll_no, saved_paths)
            flash(f"✅ {name} registered successfully!", "success")
        except Exception as e:
            flash(f"❌ Registration failed: {e}", "error")

        return redirect(url_for("register"))

    # GET request → just show the form
    return render_template("register.html")











# ============================================================
# ROUTE 3 — Take Attendance
# ============================================================
@app.route("/attendance", methods=["GET", "POST"])
def attendance():
    # --------------------------------------------------------
    # PURPOSE: Handle attendance taking
    #
    # GET  → show upload form
    # POST → process class photos → generate CSV → download
    # --------------------------------------------------------

    if request.method == "POST":

        # STEP 1 — Get uploaded class photos
        photos = request.files.getlist("photos")

        if len(photos) == 0:
            flash("❌ Please upload at least one class photo!", "error")
            return redirect(url_for("attendance"))

        # STEP 2 — Save uploaded photos temporarily
        saved_paths = []
        for photo in photos:
            if photo and allowed_file(photo.filename):
                filename = secure_filename(f"class_{photo.filename}")
                path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                photo.save(path)
                saved_paths.append(path)

        if len(saved_paths) == 0:
            flash("❌ No valid photos uploaded!", "error")
            return redirect(url_for("attendance"))

        # STEP 3 — Process photos and generate CSV
        try:
            csv_path = take_attendance(saved_paths)

            if csv_path and os.path.exists(csv_path):
                # STEP 4 — Send CSV to browser for download
                return send_file(
                    csv_path,
                    as_attachment=True,  # forces download
                    download_name="attendance.csv"
                )
            else:
                flash("❌ Could not generate attendance!", "error")

        except Exception as e:
            flash(f"❌ Error: {e}", "error")

        return redirect(url_for("attendance"))

    # GET request → show upload form
    return render_template("attendance.html")












# ============================================================
# ROUTE 4 — View Database
# ============================================================
@app.route("/students")
def students():
    # --------------------------------------------------------
    # PURPOSE: Show all registered students
    # --------------------------------------------------------
    data = load_database()
    return render_template(
        "students.html",
        students=data["students"]
    )
    
    
    
    
    
    
    
    # ============================================================
# ROUTE 5 — Clear Attendance
# PURPOSE: Delete temporary uploaded photos from static/uploads
# ============================================================
@app.route("/clear-attendance", methods=["POST"])
def clear_attendance():
    
    upload_folder = app.config['UPLOAD_FOLDER']  # static/uploads
    deleted = 0

    for filename in os.listdir(upload_folder):
        file_path = os.path.join(upload_folder, filename)
        try:
            os.remove(file_path)
            deleted += 1
        except Exception as e:
            print(f"Could not delete {filename}: {e}")

    flash(f"✅ Cleared {deleted} temporary photos!", "success")
    return redirect(url_for("students"))














# ============================================================
# ROUTE 6 — Clear Database
# PURPOSE: Delete ALL student data including:
#          - dataset/ photos
#          - attendance/ CSV files
#          - resets database.json
# ============================================================
@app.route("/clear", methods=["POST"])
def clear_database():

    # STEP 1 — Reset database.json to empty
    empty_data = {"students": []}
    save_database(empty_data)

    # STEP 2 — Delete all photos in dataset/
    dataset_folder = "dataset"
    for filename in os.listdir(dataset_folder):
        file_path = os.path.join(dataset_folder, filename)
        try:
            os.remove(file_path)
        except Exception as e:
            print(f"Could not delete {filename}: {e}")

    # STEP 3 — Delete all CSV files in attendance/
    attendance_folder = "attendance"
    for filename in os.listdir(attendance_folder):
        if filename.endswith(".csv"):
            file_path = os.path.join(attendance_folder, filename)
            try:
                os.remove(file_path)
            except Exception as e:
                print(f"Could not delete {filename}: {e}")

    flash("✅ Database cleared! All students, photos and attendance removed.", "success")
    return redirect(url_for("students"))













# ============================================================
# RUN THE APP
# ============================================================
if __name__ == "__main__":
    # Create upload folder if it doesn't exist
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    print("🚀 Starting Attendance System...")
    print("📱 Open http://localhost:5000 in your browser")

    app.run(debug=True)