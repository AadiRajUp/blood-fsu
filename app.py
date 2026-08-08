from flask import Flask, render_template, request, jsonify
import json
from db import *
app = Flask(__main__)


@app.get('/')
def get_home():
    return render_template('index.html')


@app.post('/request')
def handle_request():
    data = request.form
    name = data.get("name")
    message = data.get("message")
    email = data.get("email")
    contactnumber = data.get("contactnumber")
    bloodgroup = data.get("bloodgroup")
    address = data.get("address")
    is_urgent = True if data.get("urgency")=="yes" else False
    if name == None or message == None or email == None or contactnumber == None or bloodgroup == None or address == None:
        return jsonify({"message":"form data incomplete"}), 400
    insertRequest(data) # bug here
    emails = getBloodEmail(bloodgroup) # gets all emails from the db 
    subject,body = getSubjectAndBody(name,message,email,contactnumber,bloodgroup,address,is_urgent)
    sendMailLoop(emails,subject,body)
    return {"message":"success"}, 200
@app.post('/register')
def handle_registration():
    data = request.form
    name = data.get("name")
    email = data.get("email")
    bloodtype = data.get("bloodtype")
    contactnumber = data.get("contactnumber")
    if name == None or email == None or bloodtype == None or contactnumber == None:
        return jsonify({"message":"form data incomplete"}),400
    insertDonor(data)
    return jsonify({"message":"success"}),200

@app.route('/library/auth/google/callback')
def auth_callback():
    token = oauth.google.authorize_access_token()
    user = token['userinfo']
    email = user.get('email')
    verified = user.get("email_verified", False)

    if verified:
        session['verified'] =  True
        session['email'] = email
        return redirect('/final_validation')


def getSubjectAndBody(name,message,email,contactnumber,bloodgroup,address,is_urgent):
    subject = ("URGENT" if is_urgent else "") +  f"{bloodgroup} blood needed in {address}"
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
