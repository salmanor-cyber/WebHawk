import os
from connection import get_connection


def init_database():
    conn = get_connection()

    try:
        schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")

        with open(schema_path, "r") as schema_file:
            schema_sql = schema_file.read()

        cursor = conn.cursor()
        cursor.execute(schema_sql)
        conn.commit()
        cursor.close()

        print("Database tables created successfully")

    except Exception as error:
        conn.rollback()
        print("Error while creating database tables:", error)

    finally:
        conn.close()


if __name__ == "__main__":
    init_database()