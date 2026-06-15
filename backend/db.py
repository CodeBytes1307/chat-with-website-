import psycopg2
import os
from dotenv import load_dotenv
from pgvector.psycopg2 import register_vector

load_dotenv()

def get_connection():
    """Returns a connection to the PostgreSQL database"""
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", 5432),
        dbname=os.getenv("DB_NAME", "chatweb"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "")
    )
    register_vector(conn)
    return conn

def test_connection():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT version();")
        version = cur.fetchone()
        print(f"✅ Connected to PostgreSQL: {version[0]}")
        cur.execute("SELECT COUNT(*) FROM chunks;")
        count = cur.fetchone()
        print(f"✅ Chunks table exists. Rows: {count[0]}")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    test_connection()