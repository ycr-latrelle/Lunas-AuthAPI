from flask import Flask, request, jsonify
import firebase_admin
import requests
import json
import os
from firebase_admin import credentials, auth, firestore

app = Flask(__name__)

try:
    raw = os.environ.get("FIREBASE_CREDENTIALS")
    if raw:
        cred_dict = json.loads(raw)
        cred = credentials.Certificate(cred_dict)
    else:
        cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    print("Firebase initialized")
except Exception as e:
    print("Firebase init error:", e)

@app.route('/')
def home():
    return "Server is running"

@app.route('/register', methods=['POST'])
def register_user():
    try:
        data = request.get_json()
        first_name = data.get("firstName")
        last_name = data.get("lastName")
        email = data.get("email")
        password = data.get("password")
        print("REGISTER HIT:", data)
        if not first_name or not last_name or not email or not password:
            return jsonify({"message": "Missing fields"}), 400
        firebase_user = auth.create_user(email=email, password=password)
        db.collection("users").document(firebase_user.uid).set({
            "firstName": first_name,
            "lastName": last_name,
            "email": email
        })
        return jsonify({"message": "User registered successfully"}), 200
    except Exception as e:
        print("ERROR:", e)
        return jsonify({"message": str(e)}), 400

@app.route('/login', methods=['POST'])
def login_user():
    try:
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")
        print("LOGIN HIT:", data)
        if not email or not password:
            return jsonify({"message": "Missing email or password"}), 400
        url = "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=AIzaSyAT6l6wtjAjU_KZV4mb_BAxMvqC7uEjkVg"
        payload = {"email": email, "password": password, "returnSecureToken": True}
        response = requests.post(url, json=payload)
        res_data = response.json()
        if response.status_code != 200:
            return jsonify({"message": res_data.get("error", {}).get("message", "Login failed")}), 400
        return jsonify({
            "message": "Login successful",
            "idToken": res_data.get("idToken"),
            "email": res_data.get("email")
        }), 200
    except Exception as e:
        return jsonify({"message": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000, debug=True)