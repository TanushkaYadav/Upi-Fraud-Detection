from database.db_config import get_db_connection
from backend.otp_service import generate_otp, verify_otp
import mysql.connector



# def register_user(name, email, mobile, address, state, zipcode):
#     conn = get_db_connection()
#     cursor = conn.cursor()

#     try:
#         query = """
#         INSERT INTO users
#         (name, email, mobile, address, state, zipcode, role)
#         VALUES (%s, %s, %s, %s, %s, %s, 'USER')
#         """
#         cursor.execute(query, (
#             name, email.lower(), mobile, address, state, zipcode
#         ))
#         conn.commit()
#         return True, "Account created successfully"

#     except Exception as e:
#         return False, str(e)

#     finally:
#         cursor.close()
#         conn.close()




def register_user(name, email, mobile, address, state, zipcode):
    conn = get_db_connection()
    cursor = conn.cursor()

    # 🔎 CHECK DUPLICATES FIRST
    cursor.execute(
        "SELECT email, mobile FROM users WHERE email = %s OR mobile = %s",
        (email, mobile)
    )
    existing = cursor.fetchall()

    if existing:
        emails = [row[0] for row in existing]
        mobiles = [row[1] for row in existing]

        if email in emails and mobile in mobiles:
            return False, "Email and mobile number already registered"
        elif email in emails:
            return False, "Email already registered"
        elif mobile in mobiles:
            return False, "Mobile number already registered"

    # ✅ NO DUPLICATES → INSERT
    try:
        cursor.execute(
            """
            INSERT INTO users (name, email, mobile, address, state, zipcode)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (name, email, mobile, address, state, zipcode)
        )
        conn.commit()
        return True, "Account created successfully. Please login."

    except mysql.connector.Error:
        conn.rollback()
        return False, "Registration failed. Please try again."

    finally:
        cursor.close()
        conn.close()



def send_login_otp(email):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT email FROM users WHERE email = %s", (email,))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if user:
        generate_otp(email)
        return True, "OTP sent to registered email (mock)"
    else:
        return False, "Email not registered"


def login_with_otp(email, otp):
    from time import time

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cursor.fetchone()

    if not user:
        return False, "Enter registered email id", None

    # OTP not generated
    if not user["otp"] or not user["otp_expiry"]:
        return False, "OTP expired. Please resend OTP.", None

    # OTP expired
    if time() > user["otp_expiry"]:
        return False, "OTP expired. Please resend OTP.", None

    # OTP mismatch
    if int(user["otp"]) != int(otp):
        return False, "Invalid OTP", None

    # SUCCESS → clear OTP
    cursor.execute(
        "UPDATE users SET otp=NULL, otp_expiry=NULL WHERE email=%s",
        (email,)
    )
    conn.commit()

    return True, "Login successful", user

