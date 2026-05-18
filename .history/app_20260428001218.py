import datetime
import time
import numpy as np
import pandas as pd
import joblib
from database.db_config import get_db_connection
from flask import Flask, render_template, request, flash, redirect, url_for, session
from backend.auth_service import send_login_otp, login_with_otp, register_user
from backend.merchant_service import create_merchant
from backend.otp_service import generate_otp, verify_otp
from functools import wraps

# from flask import Flask, render_template, request, redirect, url_for, session




app = Flask(__name__)
app.secret_key = "secret_key_for_flash"


# ================= GLOBAL ROUTE PROTECTION =================

# @app.before_request
# def restrict_routes():

#     public_endpoints = [
#         "login_page",
#         "register_page",
#         "admin_login",
#         "admin_register",
#         "verify_admin_otp",
#         "static"
#     ]

#     # Allow public
#     if request.endpoint in public_endpoints:
#         return

#     # -------- ADMIN ROUTES --------
#     if request.endpoint and request.endpoint.startswith("admin_"):
#         if "admin_email" not in session:
#             return redirect(url_for("admin_login"))
#         return

#     # -------- ALL OTHER ROUTES REQUIRE USER LOGIN --------
#     if "user" not in session:
#         return redirect(url_for("login_page"))



# ================= USER LOGIN REQUIRED =================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login_page"))
        return f(*args, **kwargs)
    return decorated_function


# ================= ADMIN LOGIN REQUIRED =================
# def admin_required(f):
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if "admin_email" not in session:
#             return redirect(url_for("admin_login"))
#         return f(*args, **kwargs)
#     return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated




def public_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        # If user already logged in
        if "user" in session:
            return redirect(url_for("dashboard"))

        # If admin already logged in
        if "admin_email" in session:
            return redirect(url_for("admin_dashboard"))

        return f(*args, **kwargs)

    return decorated_function




# ================= PREVENT BACK BUTTON AFTER LOGOUT =================
@app.after_request
def add_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response



# ================= ML MODEL LOADING =================
fraud_model = joblib.load("ml_model/fraud_pipeline.pkl")

# MODEL_PATH = "models/fraud_model.pkl"
# ENCODER_PATH = "models/label_encoders.pkl"

# model = joblib.load(MODEL_PATH)
# encoders = joblib.load(ENCODER_PATH)

# def predict_fraud(merchant_upi, amount, category, state, age):
#     """
#     Returns 1 = High Risk
#             0 = Safe
#     """

#     # Encode categorical values
#     category_enc = encoders["category"].transform([category])[0]
#     state_enc = encoders["states"].transform([state])[0]

#     features = np.array([[
#         amount,
#         age,
#         category_enc,
#         state_enc
#     ]])

#     prediction = model.predict(features)[0]
#     return int(prediction)



# def predict_fraud(merchant_upi, amount, category, state, age):
    
#     category_enc = encoders["category"].transform([category])[0]
#     state_enc = encoders["states"].transform([state])[0]

#     # Provide dummy values for missing features
#     transaction_type = 0
#     device_type = 0
#     hour = 12
#     is_weekend = 0
#     merchant_risk = 0

#     features = np.array([[
#         amount,
#         age,
#         category_enc,
#         state_enc,
#         transaction_type,
#         device_type,
#         hour,
#         is_weekend,
#         merchant_risk
#     ]])

#     prediction = model.predict(features)[0]

#     try:
#         probability = model.predict_proba(features)[0][1] * 100
#         probability = round(probability, 2)
#     except:
#         probability = 100.0 if prediction == 1 else 0.0

#     return int(prediction), probability





def is_registered_email(email):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT 1 FROM users WHERE email = %s",
        (email,)
    )
    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return result is not None


# ---------------- LOGIN PAGE ----------------
@app.route("/", methods=["GET", "POST"])
@public_only
def login_page():
    if request.method == "POST":
        action = request.form.get("action")
        email = request.form.get("email") or session.get("otp_email")



        if not email:
            flash("Email is required")
            return render_template("login.html", email=email)

        email = email.lower().strip()

        if action == "send_otp":
            # ✅ STEP A: check if email is registered
            if not is_registered_email(email):

                flash("Enter registered email id", "danger")
                return render_template("login.html", email=email)

            # ✅ STEP B: email valid → proceed
            session["otp_email"] = email
            session["otp_time"] = time.time()
            session["otp_active"] = True

            otp = generate_otp(email)

            # Demo-only OTP popup
            flash(f"Your OTP is: {otp}", "otp")
            flash("OTP sent successfully", "success")

            return render_template("login.html", email=email)

                # success, msg = send_login_otp(email)
                # flash(msg)


        elif action == "login":
            otp = request.form.get("otp")
            if not otp:
                flash("Please enter OTP", "danger")
                # session["otp_active"] = True
                return render_template("login.html")
            
            #To stop otp from copy pasting
            elif not otp.isdigit():
                flash("OTP must be numeric do not copy paste it", "danger")
                # session["otp_active"] = True
                return render_template("login.html",show_otp=True)

            else:
                email = session.get("otp_email")
                success, msg, user = login_with_otp(email, int(otp))

                if success:
                    session.pop("otp_active", None)
                    session.pop("otp_email", None)
                    session["user"] = {
                        "user_id": user["user_id"],
                        "name": user["name"],
                        "email": user["email"],
                        "mobile": user["mobile"]
                    }
                    # return redirect("/dashboard")
                    flash("Login successful", "success")

                    # ⛔ DO NOT redirect yet
                    return render_template("login.html", redirect_after_login=True)
                
                

                else:
                    if "expired" in msg.lower():
                        session.pop("otp_active", None)   # ⛔ stop timer
                    flash(msg, "danger")   # ✅ category added
                    return render_template("login.html")

    return render_template("login.html")


#login with otp

def login_with_otp(email, otp):
    # 🔐 Verify OTP first
    is_valid, msg = verify_otp(email, otp)

    if not is_valid:
        return False, msg, None

    # ✅ OTP correct → fetch user
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT user_id, name, email, mobile FROM users WHERE email = %s",
        (email,)
    )
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if not user:
        return False, "User not found", None

    return True, "Login successful", user


# ---------------- REGISTER PAGE ----------------
@app.route("/register", methods=["GET", "POST"])
@public_only
def register_page():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        mobile = request.form.get("mobile")
        address = request.form.get("address")
        state = request.form.get("state")
        zipcode = request.form.get("zipcode")

        email = email.lower().strip()

        success, msg = register_user(
            name, email, mobile, address, state, zipcode
        )

        flash(msg, "success" if success else "danger")

        if success:
            return render_template("register.html")

    return render_template("register.html")




# ---------------- ADMIN REGISTER PAGE ----------------
@app.route("/admin_register", methods=["GET", "POST"])
@public_only
def admin_register():

    if request.method == "POST":

        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        email = email.lower().strip()

        if not name or not email or not password:
            flash("All fields are required", "danger")
            return render_template("admin_register.html")

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Check if admin already exists
        cursor.execute("SELECT * FROM admins WHERE email=%s", (email,))
        existing = cursor.fetchone()

        if existing:
            flash("Admin already exists with this email", "danger")
            cursor.close()
            conn.close()
            return render_template("admin_register.html")

        # Insert new admin
        cursor.execute(
            "INSERT INTO admins (name, email, password) VALUES (%s, %s, %s)",
            (name, email, password)
        )
        conn.commit()

        cursor.close()
        conn.close()

        flash("Admin account created successfully", "success")
        return render_template("admin_register.html")

    return render_template("admin_register.html")



# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
@login_required
def dashboard():
    if "user" not in session:
        return redirect("/")
    
    # ✅ READ & CLEAR RESULT (prevents popup repeating)
    txn_result = session.pop("txn_result", None)

    user_id = session["user"]["user_id"]
    user_mobile = session["user"]["mobile"]

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True,buffered=True)

    # ---- Merchant Info ----
    cursor.execute(
        "SELECT merchant_upi, fraud_flag FROM merchants WHERE user_id = %s",
        (user_id,)
    )
    merchant = cursor.fetchone()
    is_merchant = True if merchant else False

    # ---- Transaction Count ----
    cursor.execute(
        "SELECT COUNT(*) AS total FROM transactions WHERE sender_upi = %s",
        (user_mobile,)
    )
    txn_count = cursor.fetchone()["total"]

    # ---- Risky Transaction Count ----
    cursor.execute(
        """
        SELECT COUNT(*) AS risky_count
        FROM transactions
        WHERE sender_upi = %s AND status = 'RISKY'
        """,
        (user_mobile,)
    )
    risky_txns = cursor.fetchone()["risky_count"]

    # ---- Fraud Risk Decision ----
    if merchant and merchant.get("fraud_flag") == 1:
        fraud_risk = "HIGH"
    elif risky_txns >= 3:
        fraud_risk = "MEDIUM"
    else:
        fraud_risk = "LOW"

    # ✅ CLOSE ONLY ONCE — AT THE END
    cursor.close()
    conn.close()


    return render_template(
        "dashboard.html",
        user=session["user"],
        merchant=merchant,
        is_merchant=is_merchant,
        transaction_count=txn_count,
        fraud_risk=fraud_risk,
        txn_result=txn_result
    )



# ---------------- MAKE PAYMENT ----------------

@app.route("/make_payment", methods=["GET", "POST"])
@login_required
def make_payment():
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        merchant_upi = request.form.get("merchant_upi")
        amount = request.form.get("amount")

        if not merchant_upi or not amount:
            flash("All fields are required", "danger")
            return redirect("/make_payment")

        # ---------------- ML INPUT ----------------
        now = datetime.datetime.now()

        input_data = pd.DataFrame([{
            "trans_hour": now.hour,
            "trans_day": now.day,
            "trans_month": now.month,
            "trans_year": now.year,
            "category": "general",          # default for now
            "age": 25,              # default
            "trans_amount": float(amount),
            "states": "Maharashtra",            # default
            "zip": 411001,
            "upi_number": str(merchant_upi)
        }])

        # ---------------- CHECK MERCHANT FRAUD FLAG ----------------
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True,buffered=True)

        cursor.execute(
            "SELECT fraud_flag FROM merchants WHERE merchant_upi = %s",
            (merchant_upi,)
        )
        merchant = cursor.fetchone()

        cursor.close()
        conn.close()

        # ---------------- DECIDE STATUS ----------------
        status = "SAFE"

        if merchant and merchant["fraud_flag"] == 1:
            # 🚨 DB FLAG OVERRIDES EVERYTHING
            status = "RISKY"
        else:
            # 🔮 ML prediction only if merchant is not flagged
            # fraud_pred = model.predict(input_data)[0]
            # fraud_pred = fraud_model.predict(input_data)[0]
            # if fraud_pred == 1:
            #     status = "RISKY"
           # status = "SAFE"
        
    # 🔮 ML prediction
         fraud_pred = fraud_model.predict(input_data)[0]

         if fraud_pred == 1:
            status = "RISKY"
         else:
            status = "SAFE" 


        # ---------------- RISKY CONFIRMATION ----------------
        if status == "RISKY":
            session["pending_txn"] = {

                "sender_upi": session["user"]["mobile"],
                "merchant_upi": merchant_upi,
                "amount": amount,
                "status": status
            }
            # flash("⚠️ This transaction is risky. Please confirm to proceed.", "danger")
            return redirect("/confirm_payment")
        
    
        # ---------------- SAFE TRANSACTION INSERT ----------------
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(

            """
            INSERT INTO transactions
            (sender_upi, merchant_upi, amount, status)
            VALUES (%s, %s, %s, %s)
          """,
          (
              session["user"]["mobile"],
              merchant_upi,
              amount,
              "SAFE"
          )
        )

        conn.commit()
        cursor.close()
        conn.close()

        session["txn_result"] = "SAFE"

        # ✅ SAFE PAYMENT RESULT (for modal popup)
        session["txn_result"] = "SAFE"

        return redirect("/dashboard")


    return render_template("make_payment.html")





# ---------------- CONFIRM PAYMENT ----------------

@app.route("/confirm_payment", methods=["GET", "POST"])
@login_required
def confirm_payment():
    if "pending_txn" not in session:
        flash("No pending transaction found.", "warning")
        return redirect("/dashboard")
    
    txn = session["pending_txn"]

    if request.method == "POST":
        action = request.form.get("action")  # confirm / cancel
        
         # 🚫 SAFETY CHECK: prevent double execution
        if txn.get("processed") == True:
            flash("Transaction already processed.", "info")
            return redirect("/dashboard")

        conn = get_db_connection()
        cursor = conn.cursor()

        if action == "confirm":
            cursor.execute(
                """
                INSERT INTO transactions
                (sender_upi, merchant_upi, amount, status)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    txn["sender_upi"],
                    txn["merchant_upi"],
                    txn["amount"],
                    "RISKY"
                )
            )

            # 🔐 store txn result (used ONLY once)
            session["txn_result"] = "RISKY"
            flash("Risky payment completed", "warning")

        elif action == "cancel":
            cursor.execute(
                """
                INSERT INTO transactions
                (sender_upi, merchant_upi, amount, status)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    txn["sender_upi"],
                    txn["merchant_upi"],
                    0,
                    "CANCELLED"
                )
            )

            session["txn_result"] = "CANCEL"
            flash("Transaction cancelled", "info")


        conn.commit()
        cursor.close()
        conn.close()

        # ✅ MARK AS PROCESSED & REMOVE
        txn["processed"] = True
        session.pop("pending_txn",None)
        return redirect("/dashboard")

    return render_template("confirm_payment.html", txn_status="RISKY")




# ---------------- MERCHANT ----------------


@app.route("/become_merchant", methods=["GET", "POST"])
@login_required
def become_merchant():
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        category = request.form.get("category")
        merchant_upi = request.form.get("merchant_upi")

        if not category or not merchant_upi:
            flash("All fields are required", "error")
            return redirect("/become_merchant")

        # ==============================
        # PART 3 — UPI OWNERSHIP CHECK ✅
        # ==============================
        user_mobile = str(session["user"]["mobile"])

        if merchant_upi != user_mobile:
            flash(
                "You can only register your own UPI ID (your mobile number).",
                "error"
            )
            return redirect("/become_merchant")

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # ====================================
        # PART 2 — DUPLICATE MERCHANT CHECK 🧠
        # ====================================
        cursor.execute(
            """
            SELECT 1 FROM merchants
            WHERE merchant_upi = %s AND category = %s
            """,
            (merchant_upi, category)
        )

        duplicate = cursor.fetchone()

        if duplicate:
            cursor.close()
            conn.close()
            flash(
                "This UPI is already registered under the selected category.",
                "error"
            )
            return redirect("/become_merchant")

        # ==============================
        # INSERT MERCHANT ✅
        # ==============================
        try:
            cursor.execute(
                """
                INSERT INTO merchants (user_id, merchant_upi, category, fraud_flag)
                VALUES (%s, %s, %s, 0)
                """,
                (session["user"]["user_id"], merchant_upi, category)
            )
            conn.commit()
        except Exception:
            conn.rollback()
            flash("Merchant already exists for this category.", "error")
        finally:
            cursor.close()
            conn.close()

        flash("🎉 Merchant registered successfully!", "success")
        return redirect("/become_merchant")

    return render_template("become_merchant.html")




@app.route("/transactions")
@login_required
def transactions():
    if "user" not in session:
        return redirect("/")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT transaction_id, merchant_upi, amount, status, timestamp
        FROM transactions
        WHERE sender_upi = %s
        ORDER BY timestamp DESC
        """,
        (session["user"]["mobile"],)
    )

    transactions = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("transactions.html", transactions=transactions)


def save_transaction(sender_upi, merchant_upi, amount, status):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO transactions
    (sender_upi, merchant_upi, amount, status)
    VALUES (%s, %s, %s, %s)
    """
    cursor.execute(query, (sender_upi, merchant_upi, amount, status))
    conn.commit()

    cursor.close()
    conn.close()





# ---------------- USER ANALYTICS ----------------

@app.route("/analytics")
@login_required
def analytics():

    # Prevent direct access without login
    if "user" not in session:
        return redirect(url_for("login"))

    user_mobile = session["user"]["mobile"]

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT merchant_upi, amount, status, timestamp
        FROM transactions
        WHERE sender_upi = %s
        ORDER BY timestamp DESC
    """, (user_mobile,))

    transactions = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("analytics.html", transactions=transactions)





# ----------------USER LOGOUT ----------------
# @app.route("/logout")
# def logout():
#     session.pop("admin", None)
#     session.pop("user", None)
#     session.clear()
#     return redirect("/")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))


# ---------------- ADMIN LOGOUT ----------------
# @app.route("/admin_logout")
# def admin_logout():
#     session.pop("admin", None)
#     session.pop("admin_name", None)
#     session.pop("admin_email", None)
#     return redirect("/admin_login")


@app.route("/admin_logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))




# ---------------- ADMIN LOGIN ----------------

import re
import random

@app.route("/admin_login", methods=["GET", "POST"])
@public_only
def admin_login():
    if request.method == "POST":

        action = request.form.get("action")
        email = request.form.get("email")
        password = request.form.get("password")

        if not email or not password:
            flash("All fields are required", "danger")
            return render_template("admin_login.html",
                                   email=email,
                                   password=password)

        # ✅ EMAIL FORMAT VALIDATION
        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        if not re.match(email_pattern, email):
            flash("Enter valid email address", "danger")
            return render_template("admin_login.html",
                                   email=email,
                                   password=password)

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # cursor.execute(
        #     "SELECT name, email, password FROM admins WHERE email=%s",
        #     (email,)
        # )

        cursor.execute(
            "SELECT id, name, email, password, created_at FROM admins WHERE email=%s",
            (email,)
        )


        admin = cursor.fetchone()
        cursor.close()
        conn.close()

        if not admin:
            flash("Admin not found", "danger")
            return render_template("admin_login.html",
                                   email=email,
                                   password=password)

        if admin["password"] != password:
            flash("Incorrect password", "danger")
            return render_template("admin_login.html",
                                   email=email)

        # ✅ PASSWORD CORRECT → GENERATE OTP
        otp = random.randint(100000, 999999)

        # session["admin_otp"] = otp
        # session["admin_email"] = email
        # session["admin_name"] = admin["name"]
        # session["admin_id"] = admin["id"]
        # session["admin_created"] = admin["created_at"]

        session["admin_otp"] = otp

        session["otp_time"] = time.time()
        session["otp_active"] = True

        session["temp_admin_email"] = email
        session["temp_admin_name"] = admin["name"]
        session["temp_admin_id"] = admin["id"]
        session["temp_admin_created"] = admin["created_at"]



        flash(f"{otp}", "otp")  # IMPORTANT FOR MODAL
        flash("OTP sent successfully", "success")

        return render_template("admin_login.html",
                               email=email,
                               password=password)

    return render_template("admin_login.html")




# add route to verify OTP
# @app.route("/verify_admin_otp", methods=["POST"])
# def verify_admin_otp():

#     entered_otp = request.form.get("otp")

#     if not entered_otp:
#         flash("Enter OTP", "danger")
#         return render_template("admin_login.html")

#     # if int(entered_otp) == session.get("admin_otp"):
#     #     session.pop("admin_otp", None)
#     #     return redirect("/admin_dashboard")

#     if int(entered_otp) == session.get("admin_otp"):
    
#         # Move temp session to real session
#         session["admin_email"] = session.pop("temp_admin_email", None)
#         session["admin_name"] = session.pop("temp_admin_name", None)
#         session["admin_id"] = session.pop("temp_admin_id", None)
#         session["admin_created"] = session.pop("temp_admin_created", None)

#         session.pop("admin_otp", None)

#         return redirect(url_for("admin_dashboard"))

#     else:
#         flash("Invalid OTP", "danger")
#         return render_template("admin_login.html")



# @app.route("/verify_admin_otp", methods=["POST"])
# def verify_admin_otp():

#     entered_otp = request.form.get("otp")
#     stored_otp = session.get("otp")
#     otp_time = session.get("otp_time")

#     # 1️⃣ Check if OTP exists
#     if not stored_otp or not otp_time:
#         flash("OTP expired. Please login again.", "danger")
#         return redirect(url_for("admin_login"))

#     # 2️⃣ Check expiry (60 seconds)
#     if time.time() - otp_time > 60:

#         session.pop("otp", None)
#         session.pop("otp_time", None)
#         session.pop("otp_active", None)

#         flash("OTP expired. Please request a new one.", "danger")
#         return redirect(url_for("admin_login"))

#     # 3️⃣ Check if OTP matches
#     if entered_otp == stored_otp:
#         session.pop("otp", None)
#         session.pop("otp_time", None)
#         session.pop("otp_active", None)

#         session["admin_logged_in"] = True
#         return redirect(url_for("admin_dashboard"))

#     flash("Invalid OTP", "danger")
#     return redirect(url_for("admin_login"))



# @app.route("/verify_admin_otp", methods=["POST"])
# def verify_admin_otp():

#     entered_otp = request.form.get("otp")
#     stored_otp = session.get("admin_otp")   # ✅ IMPORTANT FIX HERE
#     otp_time = session.get("otp_time")

#     # 1️⃣ Check if OTP exists
#     if not stored_otp or not otp_time:
#         flash("OTP expired. Please login again.", "danger")
#         return redirect(url_for("admin_login"))

#     # 2️⃣ Check expiry (60 seconds)
#     if time.time() - otp_time > 60:   # ✅ FIXED
#         session.pop("admin_otp", None)
#         session.pop("otp_time", None)
#         session.pop("otp_active", None)

#         flash("OTP expired. Please request a new one.", "danger")
#         return redirect(url_for("admin_login"))

#     # 3️⃣ Check if OTP matches
#     if str(entered_otp) == str(stored_otp):
#         session.pop("admin_otp", None)
#         session.pop("otp_time", None)
#         session.pop("otp_active", None)

#         session["admin_logged_in"] = True
#         return redirect(url_for("admin_dashboard"))

#     flash("Invalid OTP", "danger")
#     return redirect(url_for("admin_login"))



@app.route("/verify_admin_otp", methods=["POST"])
def verify_admin_otp():

    entered_otp = request.form.get("otp")
    stored_otp = session.get("admin_otp")
    otp_time = session.get("otp_time")

    if not stored_otp or not otp_time:
        flash("OTP expired. Please login again.", "danger")
        return redirect(url_for("admin_login"))

    if time.time() - otp_time > 60:
        session.pop("admin_otp", None)
        session.pop("otp_time", None)
        session.pop("otp_active", None)

        flash("OTP expired. Please request a new one.", "danger")
        return redirect(url_for("admin_login"))

    if str(entered_otp) == str(stored_otp):

        # ✅ CONVERT TEMP SESSION TO REAL SESSION
        session["admin_logged_in"] = True
        session["admin_email"] = session.get("temp_admin_email")
        session["admin_name"] = session.get("temp_admin_name")
        session["admin_id"] = session.get("temp_admin_id")
        session["admin_created"] = session.get("temp_admin_created")

        # ✅ CLEAN TEMP + OTP DATA
        session.pop("admin_otp", None)
        session.pop("otp_time", None)
        session.pop("otp_active", None)

        session.pop("temp_admin_email", None)
        session.pop("temp_admin_name", None)
        session.pop("temp_admin_id", None)
        session.pop("temp_admin_created", None)

        return redirect(url_for("admin_dashboard"))

    flash("Invalid OTP", "danger")
    return redirect(url_for("admin_login"))


#----------------- RESEND ADMIN OTP ----------------

@app.route("/resend_admin_otp", methods=["POST"])
def resend_admin_otp():

    if not session.get("temp_admin_email"):
        flash("Session expired. Please login again.", "danger")
        return redirect(url_for("admin_login"))

    # Generate new OTP
    import random
    otp = random.randint(100000, 999999)

    # Store new OTP and reset timer
    session["admin_otp"] = otp
    session["otp_time"] = time.time()
    session["otp_active"] = True

    # Show OTP in modal (same like login)
    flash(f"{otp}", "otp")
    flash("OTP sent successfully", "success")

    return render_template("admin_login.html")






# ---------------- ADMIN DASHBOARD ----------------
@app.route("/admin_dashboard")
@admin_required
def admin_dashboard():

    if "admin_email" not in session:
        return redirect("/admin_login")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # ---- ADMIN INFO ----
    cursor.execute(
        "SELECT id, name, email, created_at FROM admins WHERE email=%s",
        (session["admin_email"],)
    )
    admin = cursor.fetchone()

    # ---- SYSTEM SUMMARY ----
    cursor.execute("SELECT COUNT(*) AS total_users FROM users")
    total_users = cursor.fetchone()["total_users"]

    cursor.execute("SELECT COUNT(*) AS total_txn FROM transactions")
    total_txn = cursor.fetchone()["total_txn"]

    cursor.close()
    conn.close()

    return render_template(
        "admin_dashboard.html",
        admin=admin,
        total_users=total_users,
        total_txn=total_txn
    )







# MANUAL PREDICTION FOR ADMIN (USING TRAINED PIPELINE)
@app.route("/admin_manual_predict", methods=["POST"])
@admin_required
def admin_manual_predict():

    if "admin_email" not in session:
        return redirect("/admin_login")

    try:
        input_data = pd.DataFrame([{
            "trans_hour": int(request.form.get("trans_hour")),
            "trans_day": int(request.form.get("trans_day")),
            "trans_month": int(request.form.get("trans_month")),
            "trans_year": int(request.form.get("trans_year")),
            "category": request.form.get("category"),
            "age": int(request.form.get("age")),
            "trans_amount": float(request.form.get("trans_amount")),
            "states": request.form.get("states"),
            "zip": int(request.form.get("zip")),
            "upi_number": request.form.get("upi_number")
        }])

        # Predict using trained pipeline
        prediction = fraud_model.predict(input_data)[0]
        probability = fraud_model.predict_proba(input_data)[0][1] * 100
        probability = round(probability, 2)

        label = "RISKY" if prediction == 1 else "SAFE"

        flash(
            f"Prediction: {label} | Risk Probability:{probability}%",
            "warning" if prediction == 1 else "success"
        )

    except Exception as e:
        flash(f"Prediction Error: {str(e)}", "danger")

    return redirect("/admin_dashboard")




# ML RE-RUN FOR ALL TRANSACTIONS (TEST PURPOSES)
# @app.route("/admin_rerun_ml")
# @admin_required
# def admin_rerun_ml():

#     if "admin_email" not in session:
#         return redirect("/admin_login")

#     conn = get_db_connection()
#     cursor = conn.cursor(dictionary=True)

#     cursor.execute("SELECT * FROM transactions")
#     txns = cursor.fetchall()

#     risky_count = 0

#     for txn in txns:
#         # default assumptions (since not stored fully)
#         amount = float(txn["amount"])
#         age = 25
#         category = "food"
#         state = "Maharashtra"

#         result = predict_fraud("dummy", amount, category, state, age)
#         if result == 1:
#             risky_count += 1

#     cursor.close()
#     conn.close()

#     flash(f"ML re-analysis complete. Risky transactions found: {risky_count}", "info")
#     return redirect("/admin_dashboard")


# ---------------- VIEW USER TRANSACTION HISTORY (ADMIN) ----------------
@app.route("/view_user_history", methods=["GET", "POST"])
@admin_required
def view_user_history():

    user = None
    transactions = []

    if request.method == "POST":
        upi = request.form.get("upi")

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # 🔹 Get user details
        cursor.execute("""
            SELECT user_id, name, email, mobile
            FROM users
            WHERE mobile = %s
        """, (upi,))
        user = cursor.fetchone()

        # 🔹 Get transactions
        if user:
            cursor.execute("""
                SELECT *
                FROM transactions
                WHERE sender_upi = %s
                ORDER BY timestamp DESC
            """, (upi,))
            transactions = cursor.fetchall()
        else:
            flash("User not found", "danger")

        cursor.close()
        conn.close()

    return render_template(
        "view_user_history.html",
        user=user,
        transactions=transactions
    )




# ---------------- ADMIN USER MANAGEMENT ----------------
@app.route("/admin_users")
@admin_required
def admin_users():

    if "admin_email" not in session:
        return redirect("/admin_login")

    selected_user = request.args.get("user_id")

    from_date = request.args.get("from_date")
    to_date = request.args.get("to_date")

    date_condition = ""
    params = []

    if from_date and to_date:
        date_condition = " AND DATE(`timestamp`) BETWEEN %s AND %s "
        params.extend([from_date, to_date])


    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # -----------------------
    # GET ALL USERS
    # -----------------------
    cursor.execute("SELECT user_id, name, email, mobile FROM users")
    users = cursor.fetchall()

    # -----------------------
    # OVERALL SYSTEM ANALYTICS
    # -----------------------
    query = f"""
        SELECT 
            SUM(status='SAFE') AS safe_count,
            SUM(status='RISKY') AS risky_count,
            SUM(status='CANCELLED') AS cancel_count,
            COUNT(*) AS total_count
        FROM transactions
        WHERE 1=1 {date_condition}
    """
    cursor.execute(query, params)
    overall_stats = cursor.fetchone()

    # Ensure no None values
    overall_safe = (overall_stats["safe_count"] or 0) if overall_stats else 0
    overall_risky = (overall_stats["risky_count"] or 0) if overall_stats else 0
    overall_cancel = (overall_stats["cancel_count"] or 0) if overall_stats else 0

    user_stats = None
    user_info = None

    # Default chart values = overall
    safe_count = overall_safe
    risky_count = overall_risky
    cancel_count = overall_cancel

    # -----------------------
    # IF USER SELECTED
    # -----------------------
    if selected_user:
        query = f"""
            SELECT 
                SUM(status='SAFE') AS safe_count,
                SUM(status='RISKY') AS risky_count,
                SUM(status='CANCELLED') AS cancel_count,
                COUNT(*) AS total_count
            FROM transactions
            WHERE sender_upi = (
                SELECT mobile FROM users WHERE user_id=%s
            )
            {date_condition}
        """
        cursor.execute(query, [selected_user] + params)
        user_stats = cursor.fetchone()

        cursor.execute("""
            SELECT user_id, name, email, mobile
            FROM users
            WHERE user_id=%s
        """, (selected_user,))
        user_info = cursor.fetchone()

        if user_stats:
            safe_count = user_stats["safe_count"] or 0
            risky_count = user_stats["risky_count"] or 0
            cancel_count = user_stats["cancel_count"] or 0

    cursor.close()
    conn.close()

    return render_template(
        "admin_users.html",
        users=users,
        overall_stats=overall_stats,
        user_stats=user_stats,
        user_info=user_info,
        selected_user=selected_user,
        safe_count=safe_count,
        risky_count=risky_count,
        cancel_count=cancel_count
    )










if __name__ == "__main__":
    app.run(debug=True)

