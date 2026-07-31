from database.connection import get_connection


def create_session(user_id, jwt_token, ip_address, expires_at):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            INSERT INTO user_sessions (user_id, jwt_token, ip_address, expires_at)
            VALUES (%s, %s, %s, %s)
            RETURNING id, user_id, jwt_token, ip_address, created_at, expires_at, is_active;
        """

        cursor.execute(query, (user_id, jwt_token, ip_address, expires_at))
        session = cursor.fetchone()

        conn.commit()
        cursor.close()

        return {
            "id": session[0],
            "user_id": session[1],
            "jwt_token": session[2],
            "ip_address": session[3],
            "created_at": session[4],
            "expires_at": session[5],
            "is_active": session[6]
        }

    except Exception as error:
        conn.rollback()
        print("Error while creating session:", error)
        raise error

    finally:
        conn.close()
  
        
def deactivate_session(jwt_token):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            UPDATE user_sessions
            SET is_active = FALSE
            WHERE jwt_token = %s
            RETURNING id, user_id, ip_address, created_at, expires_at, is_active;
        """

        cursor.execute(query, (jwt_token,))
        session = cursor.fetchone()

        conn.commit()
        cursor.close()

        if session is None:
            return None

        return {
            "id": session[0],
            "user_id": session[1],
            "ip_address": session[2],
            "created_at": session[3],
            "expires_at": session[4],
            "is_active": session[5]
        }

    except Exception as error:
        conn.rollback()
        print("Error while deactivating session:", error)
        raise error

    finally:
        conn.close()        