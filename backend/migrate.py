import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import engine
from sqlalchemy import text

def migrate():
    with engine.begin() as conn:
        try:
            conn.execute(text("ALTER TABLE teachers ADD COLUMN subject VARCHAR(100) DEFAULT 'General'"))
            print("Successfully added 'subject' column to 'teachers' table.")
        except Exception as e:
            if "already exists" in str(e).lower() or "duplicate column" in str(e).lower():
                print("Column 'subject' already exists.")
            else:
                print(f"Error: {e}")

if __name__ == "__main__":
    migrate()
