from flask import Flask, render_template, request, jsonify,url_for,session,redirect
from authlib.integrations.flask_client import OAuth
from db import *
from sendemails import *
from flask_cors import CORS
import json
import os


app = Flask(__name__)
app.secret_key ="6767"
CORS(app)

from tables import tables_bp
app.register_blueprint(tables_bp)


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
    name = data.get("name")
    bloodtype = data.get("bloodtype")
    contactnumber = data.get("contactnumber")
    print("hello")
    if name == None or bloodtype == None or contactnumber == None:
        return jsonify({"message":"form data incomplete in login"}),400
    session['name'] = name
    session['bloodtype'] = bloodtype
    session['contactnumber'] = contactnumber
    session['redirect'] = "/register"
    redirect_uri = url_for('auth_callback',_external = True)
    return oauth.google.authorize_redirect(redirect_uri)

@app.post('/requestlogin')
def handle_request_login():
    data = request.form
    name = data.get("name")
    message = data.get("message")
    contactnumber = data.get("contactnumber")
    bloodgroup = data.get("bloodgroup")
    address = data.get("address")
    is_urgent = True if data.get("urgency")=="yes" else False
    if name == None or message == None or contactnumber == None or bloodgroup == None or address == None:
        return jsonify({"message":"form data incomplete"}), 400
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
    data = dict(
    name = session.get('name'),
    message = session.get('message'),
    email = session.get('email'),
    contactnumber = session.get('contactnumber'),
    bloodgroup = session.get('bloodgroup'),
    address = session.get('address'),
    is_urgent = session.get('is_urgent'),
    )
    session.clear()
    insertRequest(data) # bug here
    emails = getBloodEmail(data['bloodgroup']) # gets all emails from the db 
    subject,body = getSubjectAndBody(data['name'],data['message'],data['email'],data['contactnumber'],data['bloodgroup'],data['address'],data['is_urgent'])
    sendMailLoop(emails,subject,body)
    return redirect('/')


@app.route('/register')
def handle_registration():
    if session.get('email') is None:
        return jsonify({"message":"please login with an email"})
    name = session.get("name")
    email = session.get('email')
    bloodtype = session.get("bloodtype")
    contactnumber = session.get("contactnumber")
    if name == None or email == None or bloodtype == None or contactnumber == None:
        return jsonify({"message":"form data incomplete in register"}),400
    data = dict(name=name,email=email,bloodtype=bloodtype,contactnumber=contactnumber)
    insertDonor(data)
    session.clear()
    return redirect('/')

@app.route('/library/auth/google/callback')
def auth_callback():
    redirecturl = session.pop('redirect')

    token = oauth.google.authorize_access_token()
    user = token['userinfo']
    email = user.get('email')
    verified = user.get("email_verified", False)

    if verified:
        session['verified'] =  True
        session['email'] = email
        return redirect(redirecturl)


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
