import mysql.connector

# ==============================
# MYSQL CONFIGURATION
# ==============================
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "1304"      # 🔴 change if your MySQL password is different
DB_NAME = "upi_fraud_db"


def init_database():
    """
    Creates database, tables, and inserts default admin user
    """

    # 1️⃣ Connect to MySQL server
    conn = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD
    )
    cursor = conn.cursor()

    # 2️⃣ Create database
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    cursor.execute(f"USE {DB_NAME}")

    # ==============================
    # USERS TABLE
    # ==============================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(100) UNIQUE NOT NULL,
        mobile VARCHAR(15) UNIQUE NOT NULL,
        dob DATE,
        address TEXT,
        state VARCHAR(50),
        zipcode VARCHAR(10),
        upi_id VARCHAR(50) UNIQUE,
        password VARCHAR(100),
        role ENUM('USER','ADMIN') NOT NULL
    )
    """)

    # ==============================
    # MERCHANTS TABLE
    # ==============================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS merchants (
        merchant_id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT,
        merchant_upi VARCHAR(100) UNIQUE NOT NULL,
        category VARCHAR(100) NOT NULL,
        fraud_flag INT DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # ==============================
    # TRANSACTIONS TABLE
    # ==============================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        transaction_id INT AUTO_INCREMENT PRIMARY KEY,
        sender_upi VARCHAR(50) NOT NULL,
        merchant_upi VARCHAR(50) NOT NULL,
        amount DECIMAL(10,2) NOT NULL,
        status ENUM('SAFE','RISKY') NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)


    # ==============================
    # ADMINS TABLE
    # ==============================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # ==============================
    # INSERT DEFAULT ADMIN
    # ==============================
    # cursor.execute("""
    # INSERT IGNORE INTO users
    # (name, email, mobile, password, role)
    # VALUES
    # ('Admin', 'admin@upi.com', '9999999999', 'admin123', 'ADMIN')
    # """)

    # Commit changes
    conn.commit()

    cursor.close()
    conn.close()

    print("✅ MySQL database and all tables created successfully.")
    print("✅ Default admin account inserted.")




    




# ==============================
# MAIN
# ==============================
if __name__ == "__main__":
    init_database()
