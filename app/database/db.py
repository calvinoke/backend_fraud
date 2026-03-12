from sqlalchemy import create_engine, MetaData, text
from sqlalchemy.exc import OperationalError
from ..core.config import DATABASE_URL

# Create SQLAlchemy engine with echo for debugging
engine = create_engine(DATABASE_URL, echo=True, future=True)

# Initialize metadata
metadata = MetaData()

# Optional: Test DB connection on import
try:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))  # wrap query with text()
        print("Database connection successful")
except OperationalError as e:
    print(f"Database connection failed: {e}")
    # Optionally exit if DB is not reachable
    # import sys; sys.exit(1)