import os
import re
import smtplib

from flask import Flask, flash, render_template, request, url_for, session, redirect
from authlib.integrations.flask_client import OAuth
from db import *
from sendemails import *
from flask_cors import CORS


app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY") or os.urandom(32)
CORS(app)

from tables import tables_bp
app.register_blueprint(tables_bp)

createdb()

VALID_BLOOD_TYPES = {"A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"}


oauth = OAuth(app)

oauth.register(
    name='google',
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)

@app.get('/')
def get_home():
    return render_template('fsu-blood-donor.html')
@app.get('/requestblood')
def get_request_blood():
    return render_template('fsu-blood-request.html')
@app.post("/login")
def handle_login():
    data = request.form
    name = data.get("name", "").strip()
    bloodtype = data.get("bloodtype", "").strip()
    contactnumber = data.get("contactnumber", "").strip()
    residence = data.get("address", "").strip()
    if (
        not name
        or bloodtype not in VALID_BLOOD_TYPES
        or not residence
        or not re.fullmatch(r"[0-9()+\-\s]{7,}", contactnumber)
    ):
        flash("Please complete all fields with valid information.", "error")
        return redirect(url_for("get_home"))
    session['name'] = name
    session['bloodtype'] = bloodtype
    session['contactnumber'] = contactnumber
    session['residence'] = residence
    session['redirect'] = "/register"
    redirect_uri = url_for('auth_callback',_external = True)
    return oauth.google.authorize_redirect(redirect_uri)

@app.post('/requestlogin')
def handle_request_login():
    data = request.form
    name = data.get("name", "").strip()
    message = data.get("message", "").strip()
    contactnumber = data.get("contactnumber", "").strip()
    bloodgroup = data.get("bloodgroup", "").strip()
    address = data.get("address", "").strip()
    urgency = data.get("urgency", "").strip()
    if (
        not name
        or not message
        or not address
        or bloodgroup not in VALID_BLOOD_TYPES
        or urgency not in {"yes", "no"}
        or not re.fullmatch(r"[0-9()+\-\s]{7,}", contactnumber)
    ):
        flash("Please complete all fields with valid information.", "error")
        return redirect(url_for("get_request_blood"))
    is_urgent = urgency == "yes"
    session['name'] = name
    session['message'] = message
    session['contactnumber'] = contactnumber
    session['bloodgroup'] = bloodgroup
    session['address'] = address
    session['is_urgent'] = is_urgent
    session['redirect'] = '/request'
    redirect_uri = url_for('auth_callback',_external = True)
    return oauth.google.authorize_redirect(redirect_uri)
@app.route('/request')
def handle_request():
    email = session.get('email')
    if not email or session.get("verified") is not True:
        flash("Please sign in with a verified Google account to submit your request.", "error")
        return redirect(url_for("get_request_blood"))
    data = dict(
    name = session.get('name'),
    message = session.get('message'),
    email = email,
    contactnumber = session.get('contactnumber'),
    bloodgroup = session.get('bloodgroup'),
    address = session.get('address'),
    is_urgent = session.get('is_urgent'),
    )
    if (
        not data["name"]
        or not data["message"]
        or not data["contactnumber"]
        or not data["address"]
        or data["bloodgroup"] not in VALID_BLOOD_TYPES
        or not isinstance(data["is_urgent"], bool)
    ):
        session.clear()
        flash("Your request details were incomplete. Please submit the form again.", "error")
        return redirect(url_for("get_request_blood"))
    session.clear()
    insertRequest(data)
    emails = getBloodEmail(data['bloodgroup'])
    if not emails:
        flash(
            "Your request was recorded, but there are no registered donors with that blood group yet.",
            "warning",
        )
        return redirect(url_for("get_home"))

    subject, body = getSubjectAndBody(
        data['name'], data['message'], data['email'], data['contactnumber'],
        data['bloodgroup'], data['address'], data['is_urgent'],
    )
    try:
        failed_count = sendMailLoop(emails, subject, body)
    except (OSError, RuntimeError, smtplib.SMTPException):
        app.logger.exception("Blood request was saved, but donor notification failed")
        flash(
            "Your request was recorded, but donor notifications could not be sent. Please contact FSU directly.",
            "warning",
        )
    else:
        if failed_count:
            app.logger.error("Could not notify %d donor(s) about request", failed_count)
            flash(
                "Your request was recorded, but some donor notifications could not be sent. Please contact FSU directly.",
                "warning",
            )
        else:
            flash("Your blood request was submitted successfully.", "success")
    return redirect(url_for("get_home"))


@app.route('/register')
def handle_registration():
    if session.get('email') is None or session.get("verified") is not True:
        flash("Please sign in with a verified Google account to register as a donor.", "error")
        return redirect(url_for("get_home"))
    name = session.get("name")
    email = session.get('email')
    bloodtype = session.get("bloodtype")
    contactnumber = session.get("contactnumber")
    residence = session.get("residence")
    if (
        not name
        or not email
        or bloodtype not in VALID_BLOOD_TYPES
        or not contactnumber
        or not residence
    ):
        session.clear()
        flash("Your registration details were incomplete. Please try again.", "error")
        return redirect(url_for("get_home"))
    data = dict(
        name=name,
        email=email,
        bloodtype=bloodtype,
        contactnumber=contactnumber,
        residence=residence,
    )
    insertDonor(data)
    session.clear()
    flash("You are registered as a blood donor. Thank you for volunteering.", "success")
    return redirect(url_for("get_home"))

@app.route('/library/auth/google/callback')
def auth_callback():
    token = oauth.google.authorize_access_token()
    user = token['userinfo']
    email = user.get('email')
    verified = user.get("email_verified", False)
    redirecturl = session.pop('redirect', url_for("get_home"))

    if verified and email:
        session['verified'] = True
        session['email'] = email
        return redirect(redirecturl)

    session.clear()
    flash("Google could not verify your email address. Please try again with a verified account.", "error")
    return redirect(url_for("get_home"))


def getSubjectAndBody(name,message,email,contactnumber,bloodgroup,address,is_urgent):
    subject = ("URGENT " if is_urgent else "") +  f"{bloodgroup} blood needed in {address}"
    body = f"""
Hello, Person with blood, {name} is in dire need of some {bloodgroup} blood.

Blood is needed in {address} the blood recipient can be contacted through {contactnumber}.

If its possible please help.

They say, "{message}".

"Raktadan, jiban daan. Raktadan, maha daan"

Thankyou,
Free Students' Union,
Pulchowk Campus
"""
    return subject,body
if __name__=="__main__":
    app.run(debug=True)
