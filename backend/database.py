import psycopg


def get_db_connection():
    conn = psycopg.connect(
        host="localhost",
        port=5432,
        dbname="school_management",
        user="postgres",
        password="123"
    )

    return conn
