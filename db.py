import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    """Connect to Neon/PostgreSQL using the DATABASE_URL environment variable."""
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured. Add your Neon connection string in the hosting environment.")
    return psycopg2.connect(database_url, sslmode="require", cursor_factory=RealDictCursor)
