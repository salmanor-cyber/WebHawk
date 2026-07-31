from database.connection import get_connection


def get_rate_limit_record(backend_id, endpoint, ip_address):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            SELECT id, backend_id, endpoint, ip_address, request_count, window_start, is_blocked
            FROM rate_limit
            WHERE backend_id = %s AND endpoint = %s AND ip_address = %s;
        """

        cursor.execute(query, (backend_id, endpoint, ip_address))
        record = cursor.fetchone()

        cursor.close()

        if record is None:
            return None

        return {
            "id": record[0],
            "backend_id": record[1],
            "endpoint": record[2],
            "ip_address": record[3],
            "request_count": record[4],
            "window_start": record[5],
            "is_blocked": record[6]
        }

    except Exception as error:
        print("Error while fetching rate limit record:", error)
        raise error

    finally:
        conn.close()


def create_rate_limit_record(backend_id, endpoint, ip_address):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            INSERT INTO rate_limit (backend_id, endpoint, ip_address, request_count, is_blocked)
            VALUES (%s, %s, %s, 1, FALSE)
            RETURNING id, backend_id, endpoint, ip_address, request_count, window_start, is_blocked;
        """

        cursor.execute(query, (backend_id, endpoint, ip_address))
        record = cursor.fetchone()

        conn.commit()
        cursor.close()

        return {
            "id": record[0],
            "backend_id": record[1],
            "endpoint": record[2],
            "ip_address": record[3],
            "request_count": record[4],
            "window_start": record[5],
            "is_blocked": record[6]
        }

    except Exception as error:
        conn.rollback()
        print("Error while creating rate limit record:", error)
        raise error

    finally:
        conn.close()


def update_rate_limit_record(record_id, request_count, is_blocked):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            UPDATE rate_limit
            SET request_count = %s, is_blocked = %s
            WHERE id = %s
            RETURNING id, backend_id, endpoint, ip_address, request_count, window_start, is_blocked;
        """

        cursor.execute(query, (request_count, is_blocked, record_id))
        record = cursor.fetchone()

        conn.commit()
        cursor.close()

        return {
            "id": record[0],
            "backend_id": record[1],
            "endpoint": record[2],
            "ip_address": record[3],
            "request_count": record[4],
            "window_start": record[5],
            "is_blocked": record[6]
        }

    except Exception as error:
        conn.rollback()
        print("Error while updating rate limit record:", error)
        raise error

    finally:
        conn.close()