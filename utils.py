
from flask import Flask, request, render_template, jsonify, session, redirect, url_for
from twilio.rest import Client
import os
from pymongo import MongoClient

app = Flask(__name__)
app.secret_key = "your_secret_key"

# MongoDB Connection
client = MongoClient("mongodb://localhost:27017/")
db = client["timetable_db"]

# # Twilio API Credentials (Get from Twilio Dashboard)
# TWILIO_ACCOUNT_SID = ""
# TWILIO_AUTH_TOKEN = ""
# TWILIO_WHATSAPP_NUMBER = ""  # Twilio sandbox number

client_twilio = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

def send_whatsapp_message(to_number, message):
    """Function to send WhatsApp message"""
    client_twilio.messages.create(
        from_=TWILIO_WHATSAPP_NUMBER,
        body=message,
        to=f"whatsapp:{7845081409}"
    )

@app.route('/admin/create_timetable', methods=['POST'])
def create_timetable():
    if not session.get("admin_logged_in"):
        return redirect(url_for('admin_login'))

    # Collect timetable details from form
    days = request.form.get("days")
    start_time = request.form.get("start_time")
    end_time = request.form.get("end_time")
    break_time = request.form.get("break_time")
    lunch_time = request.form.get("lunch_time")
    total_subjects = int(request.form.get("total_subjects"))
    teacher_subjects = request.form.get("teacher_subjects").split(",")  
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

    # Send WhatsApp notification to concerned teacher
    for teacher in teacher_subjects:
        teacher_id, subject = teacher.strip().split(" - ")
        teacher_data = db.teachers.find_one({"teacher_id": teacher_id})
        
        if teacher_data:
            teacher_phone = teacher_data.get("phone")
            message = f"Hello {teacher_data['name']}, your class for {subject} is scheduled.\nDays: {days}\nTime: {start_time} - {end_time}"
            send_whatsapp_message(teacher_phone, message)

    return render_template('timetable.html', timetable=timetable_data)
