import os
from dotenv import load_dotenv
import psycopg2

load_dotenv()  # якщо є app/.env

def get_conn():
    host = os.getenv("DB_HOST", "localhost")
    port = int(os.getenv("DB_PORT", "5432"))
    dbname = os.getenv("DB_NAME", "hr_db")
    user = os.getenv("DB_USER", "hr_user")
    password = os.getenv("DB_PASSWORD", "hr_pass")

    return psycopg2.connect(
        host=host,
        port=port,
        dbname=dbname,
        user=user,
        password=password
    )