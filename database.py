import mysql.connector
from datetime import datetime

# Connect to MySQL
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",          # change if needed
        password="YOUR_PASSWORD",   # put your MySQL password
        database="attendance_system"
    )

# Mark attendance
def mark_attendance(name):
    conn = get_connection()
    cursor = conn.cursor()

    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    # Check duplicate
    cursor.execute(
        "SELECT * FROM attendance WHERE name=%s AND date=%s",
        (name, date)
    )

    result = cursor.fetchone()

    if result is None:
        cursor.execute(
            "INSERT INTO attendance (name, date, time) VALUES (%s, %s, %s)",
            (name, date, time)
        )
        conn.commit()
        print(f"{name} marked present")
    else:
        print(f"{name} already marked today")

    conn.close()