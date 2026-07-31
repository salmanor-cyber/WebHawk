import psycopg2


def get_connection():
    return psycopg2.connect(
        host="127.0.0.1",
        port=5433,
        database="webhawk_db",
        user="webhawk_user",
        password="webhawk_password"
    )