import mysql.connector
from database import get_connection
from werkzeug.security import generate_password_hash, check_password_hash


def signup(name, email, password):

    conn = get_connection()
    cursor = conn.cursor()

    hashed_password = generate_password_hash(password)

    query = """
    INSERT INTO users (name, email, password, role)
    VALUES (%s, %s, %s, 'User')
    """

    cursor.execute(query, (name, email, hashed_password))
    conn.commit()

    cursor.close()
    conn.close()

    return True


def login(email, password):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = "SELECT * FROM users WHERE email = %s"

    cursor.execute(query, (email,))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if user and check_password_hash(user["password"], password):
        return user

    return None

def reset_admin_password(email, new_password):

    conn = get_connection()
    cursor = conn.cursor()

    hashed_password = generate_password_hash(new_password)

    cursor.execute(
        "UPDATE users SET password=%s, role='Admin' WHERE email=%s",
        (hashed_password, email)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return cursor.rowcount