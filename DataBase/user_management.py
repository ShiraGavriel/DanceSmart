# user_manager.py
from bson import ObjectId
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class UserManager:
    def __init__(self, db):
        self.users = db["users"]

    def sign_up_user(self, firstname, lastname, password, gmail):
        if self.users.find_one({"gmail": gmail}):
            raise ValueError("משתמש עם Gmail זה כבר קיים")
        user_data = {
            "firstname": firstname,
            "lastname": lastname,
            "password": generate_password_hash(password),
            "gmail": gmail,
            "created_at": datetime.utcnow()
        }
        result = self.users.insert_one(user_data)
        return str(result.inserted_id)


    def login_user(self, gmail, password):
        user = self.users.find_one({"gmail": gmail})
        if not user:
            raise ValueError("משתמש לא קיים")
        if not check_password_hash(user["password"], password):
            raise ValueError("סיסמה שגויה")

        # החזרת נתוני זיהוי לשימוש עתידי בפרויקט
        return {"user_id": str(user["_id"]),  "firstname": user["firstname"]}






