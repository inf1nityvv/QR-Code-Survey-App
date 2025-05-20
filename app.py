from flask import Flask, render_template, request, redirect, url_for
import pymongo
import qrcode
import os
from datetime import datetime

app = Flask(__name__)

# Connecting to MongoDB (it uses Docker container name)
client = pymongo.MongoClient("mongodb://localhost:27017/")
db = client["survey_db"]
surveys = db["surveys"]

# Creation of static folder for QR codes
if not os.path.exists("static"):
    os.makedirs("static")

# Create survey page
@app.route("/create", methods=["GET", "POST"])
def create_survey():
    if request.method == "POST":
        question = request.form["question"]
        survey_id = str(datetime.now().timestamp())
        vote_url = f"http://192.168.178.29:5000/vote/{survey_id}"
        
        # Generate QR code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(vote_url)
        qr.make(fit=True)
        qr_img = qr.make_image(fill="black", back_color="white")
        qr_path = f"static/qr_{survey_id}.png"
        qr_img.save(qr_path)
        qr_path = f"/static/qr_{survey_id}.png"
        
        # Save survey to MongoDB
        surveys.insert_one({
            "survey_id": survey_id,
            "question": question,
            "yes": 0,
            "no": 0,
            "qr_path": qr_path,
            "vote_url": vote_url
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

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)