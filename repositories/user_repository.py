from database.connection import get_connection


def create_user(full_name, email, password_hash):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            INSERT INTO users (full_name, email, password_hash)
            VALUES (%s, %s, %s)
            RETURNING id, full_name, email, created_at;
        """

        cursor.execute(query, (full_name, email, password_hash))
        new_user = cursor.fetchone()

        conn.commit()
        cursor.close()

        return {
            "id": new_user[0],
            "full_name": new_user[1],
            "email": new_user[2],
            "created_at": new_user[3]
        }

    except Exception as error:
        conn.rollback()
        print("Error while creating user:", error)
        raise error

    finally:
        conn.close()

def get_user_by_email(email):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            SELECT id, full_name, email, password_hash, created_at
            FROM users
            WHERE email = %s;
        """

        cursor.execute(query, (email,))
        user = cursor.fetchone()

        cursor.close()

        if user is None:
            return None

        return {
            "id": user[0],
            "full_name": user[1],
            "email": user[2],
            "password_hash": user[3],
            "created_at": user[4]
        }

    except Exception as error:
        print("Error while fetching user by email:", error)
        raise error

    finally:
        conn.close()