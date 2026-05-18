import mysql.connector
from database.db_config import get_db_connection
import qrcode
import os
from mysql.connector import IntegrityError


def create_merchant(user_id, category, merchant_upi):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            INSERT INTO merchants (user_id, category, merchant_upi)
            VALUES (%s, %s, %s)
            """,
            (user_id, category, merchant_upi)
        )
        conn.commit()

    except IntegrityError:
        cursor.close()
        conn.close()
        return False, "Merchant already exists or UPI ID already used"

    # 📁 QR directory path
    QR_DIR = os.path.join("static", "merchant_qr")

    # 🔒 SAFETY CHECK (WinError 183 fix)
    if os.path.exists(QR_DIR) and not os.path.isdir(QR_DIR):
        os.remove(QR_DIR)

    os.makedirs(QR_DIR, exist_ok=True)

    # ✅ Generate QR
    img = qrcode.make(merchant_upi)
    img.save(os.path.join(QR_DIR, f"{merchant_upi}.png"))

    cursor.close()
    conn.close()

    return True, "Merchant created successfully"
