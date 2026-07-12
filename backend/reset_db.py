import sys
import os

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.database import engine, Base

# Import all models to ensure they are registered with SQLAlchemy Base metadata
from models.admin import Admin
from models.teacher import Teacher
from models.question import Question
from models.question_option import QuestionOption
from models.feedback import Feedback
from models.user import User
from models.token import RefreshToken

def reset_database():
    print("Dropping all existing tables in the database...")
    Base.metadata.drop_all(bind=engine)
    print("All tables dropped successfully.")
    
    print("\nCreating new tables based on your models...")
    Base.metadata.create_all(bind=engine)
    print("All tables created successfully.")
    
    print("\nDatabase reset is complete!")

if __name__ == "__main__":
    reset_database()
