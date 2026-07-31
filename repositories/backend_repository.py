from database.connection import get_connection


def create_backend(user_id, service_name, target_url, api_key):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            INSERT INTO backend_registration (user_id, service_name, target_url, api_key)
            VALUES (%s, %s, %s, %s)
            RETURNING id, user_id, service_name, target_url, api_key, is_active, created_at;
        """

        cursor.execute(query, (user_id, service_name, target_url, api_key))
        backend = cursor.fetchone()

        conn.commit()
        cursor.close()

        return {
            "id": backend[0],
            "user_id": backend[1],
            "service_name": backend[2],
            "target_url": backend[3],
            "api_key": backend[4],
            "is_active": backend[5],
            "created_at": backend[6]
        }

    except Exception as error:
        conn.rollback()
        print("Error while creating backend:", error)
        raise error

    finally:
        conn.close()


def get_backends_by_user_id(user_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            SELECT id, user_id, service_name, target_url, api_key, is_active, created_at
            FROM backend_registration
            WHERE user_id = %s
            ORDER BY id;
        """

        cursor.execute(query, (user_id,))
        backends = cursor.fetchall()

        cursor.close()

        result = []

        for backend in backends:
            result.append({
                "id": backend[0],
                "user_id": backend[1],
                "service_name": backend[2],
                "target_url": backend[3],
                "api_key": backend[4],
                "is_active": backend[5],
                "created_at": backend[6]
            })

        return result

    except Exception as error:
        print("Error while fetching backends:", error)
        raise error

    finally:
        conn.close()

def get_backend_by_api_key(api_key):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            SELECT id, user_id, service_name, target_url, api_key, is_active, created_at
            FROM backend_registration
            WHERE api_key = %s AND is_active = TRUE;
        """

        cursor.execute(query, (api_key,))
        backend = cursor.fetchone()

        cursor.close()

        if backend is None:
            return None

        return {
            "id": backend[0],
            "user_id": backend[1],
            "service_name": backend[2],
            "target_url": backend[3],
            "api_key": backend[4],
            "is_active": backend[5],
            "created_at": backend[6]
        }

    except Exception as error:
        print("Error while fetching backend by api key:", error)
        raise error

    finally:
        conn.close()