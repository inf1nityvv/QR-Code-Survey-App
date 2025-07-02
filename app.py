from flask import Flask, render_template, request, redirect, url_for, send_file
import pymongo
import qrcode
import os
from datetime import datetime, timedelta
from pytz import timezone
import threading
import time 
from dotenv import load_dotenv
load_dotenv()
from io import BytesIO


app = Flask(__name__, static_folder="static", static_url_path="/static")


# Connecting to MongoDB using environment variable
mongo_uri = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')  # Modified to use env variable
client = pymongo.MongoClient(mongo_uri)
db = client["survey_db"]
surveys = db["surveys"]

# Creation of static folder for QR codes
if not os.path.exists("static"):
    os.makedirs("static")

# Cleanup expired surveys (QR codes and database entries)
def cleanup_expired_surveys():
    while True:
        tz = timezone("Europe/Berlin")
        expiration_time = datetime.now(tz) - timedelta(hours=3)
        expired_surveys = surveys.find({"created_at": {"$lt": expiration_time}})
        for survey in expired_surveys:
            qr_path = survey.get("qr_path", "").lstrip("/")
            if qr_path and os.path.exists(qr_path):
                try:
                    os.remove(qr_path)
                except OSError:
                    pass
            surveys.delete_one({"survey_id": survey["survey_id"]})
        time.sleep(3600)  # Checking every 1 hour

# Starting cleanup thread
threading.Thread(target=cleanup_expired_surveys, daemon=True).start()  # Added to start cleanup

# Create survey page
@app.route("/", methods=["GET", "POST"])
def create_survey():
    if request.method == "POST":
        question = request.form["question"]
        survey_id = str(datetime.now().timestamp())
        vote_url = f"http://{os.environ.get('LOAD_BALANCER_HOST')}/vote/{survey_id}"  # Modified to use env variable
        
        # Generate QR code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(vote_url)
        qr.make(fit=True)
        qr_img = qr.make_image(fill="black", back_color="white")
        qr_path = f"static/qr_{survey_id}.png"
        qr_img.save(qr_path)
        qr_db_path = f"/static/qr_{survey_id}.png"  # Renamed variable to avoid conflict
        
        # Save survey to MongoDB
        surveys.insert_one({
            "survey_id": survey_id,
            "question": question,
            "yes": 0,
            "no": 0,
            "qr_path": qr_db_path,
            "vote_url": vote_url,
            "created_at": datetime.now(timezone("Europe/Berlin"))  # Added timestamp
        })
        return redirect(url_for("results", survey_id=survey_id))
    return render_template("create.html")

# Results page
@app.route("/results/<survey_id>")
def results(survey_id):
    survey = surveys.find_one({"survey_id": survey_id})
    if survey:
        return render_template("results.html", survey=survey)
    return "Survey not found", 404

# Voting page
@app.route("/vote/<survey_id>", methods=["GET", "POST"])
def vote_survey(survey_id):
    survey = surveys.find_one({"survey_id": survey_id})
    if not survey:
        return "Survey not found", 404
    if request.method == "POST":
        vote = request.form["vote"]
        if vote == "yes":
            surveys.update_one({"survey_id": survey_id}, {"$inc": {"yes": 1}})
        elif vote == "no":
            surveys.update_one({"survey_id": survey_id}, {"$inc": {"no": 1}})
        return redirect(url_for("results", survey_id=survey_id))
    return render_template("vote.html", survey=survey)


@app.route("/qr/<survey_id>")
def serve_qr_fallback(survey_id):
    survey = surveys.find_one({"survey_id": survey_id})
    if not survey:
        return "Survey not found", 404

    # Re-generate QR dynamically
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(survey["vote_url"])
    qr.make(fit=True)
    img = qr.make_image(fill="black", back_color="white")

    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)