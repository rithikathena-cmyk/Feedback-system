import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.database import SessionLocal
from models.admin import Admin
from core.security import hash_password

def create_admin(username, password):
    db = SessionLocal()
    try:
        existing_admin = db.query(Admin).filter(Admin.username == username).first()
        if existing_admin:
            print(f"Admin '{username}' already exists.")
            return

        new_admin = Admin(username=username, password=password)
        db.add(new_admin)
        db.commit()
        print(f"Admin '{username}' created successfully!")
    except Exception as e:
        print(f"Error creating admin: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python create_admin.py <username> <password>")
        sys.exit(1)
    
    create_admin(sys.argv[1], sys.argv[2])
