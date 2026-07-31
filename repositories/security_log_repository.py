from database.connection import get_connection


def create_security_log(backend_id, method, endpoint, attack_type, was_blocked, ip_address):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            INSERT INTO security_logs (backend_id, method, endpoint, attack_type, was_blocked, ip_address)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id, backend_id, method, endpoint, attack_type, was_blocked, ip_address, created_at;
        """

        cursor.execute(query, (backend_id, method, endpoint, attack_type, was_blocked, ip_address))
        log = cursor.fetchone()

        conn.commit()
        cursor.close()

        return {
            "id": log[0],
            "backend_id": log[1],
            "method": log[2],
            "endpoint": log[3],
            "attack_type": log[4],
            "was_blocked": log[5],
            "ip_address": log[6],
            "created_at": log[7]
        }

    except Exception as error:
        conn.rollback()
        print("Error while creating security log:", error)
        raise error

    finally:
        conn.close()