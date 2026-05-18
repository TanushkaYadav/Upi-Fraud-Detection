import random
import time

# Temporary in-memory store (for demo)
otp_store = {}

def generate_otp(email):
    otp = random.randint(100000, 999999)
    # otp_store[email] = otp  
    otp_store[email] = {
        "otp": otp,
        "expires_at": time.time() + 60
    }
    print(f"[MOCK EMAIL OTP] OTP sent to {email}: {otp}")
    return otp


def verify_otp(email, entered_otp):
    if email not in otp_store:
        return False, "OTP expired. Please resend OTP to login."

    record = otp_store[email]

    if time.time() > record["expires_at"]:
        del otp_store[email]
        return False, "OTP expired. Please resend OTP to login."

    if record["otp"] == entered_otp:
        del otp_store[email]
        return True, "OTP verified"

    return False, "Enter Valid OTP."

