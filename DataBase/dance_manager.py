import json
import tempfile
from datetime import datetime
import os
import re
from PIL import Image
import cv2
from bson import ObjectId
from DataBase.db_manager import DatabaseManager

class DanceManager:
    """מחלקה לניהול כל הפעולות במסד הנתונים"""

    def __init__(self, db=None):
        if db is None:
            print("DEBUG: יוצר DatabaseManager")
            db_manager = DatabaseManager()
            print(f"DEBUG: db_manager נוצר: {db_manager}")
            self.db = db_manager.db
        else:
            print(f"DEBUG: משתמש ב-db שהועבר: {db}")
            self.db = db

        if self.db is None:
            raise ValueError("Database connection failed – db is None")

        print("DEBUG: מנסה ליצור collections")
        self.users_collection = self.db["users"]
        self.dances_collection = self.db["dances"]
        self.temp_dir = tempfile.mkdtemp()

        print("DEBUG: DanceManager.__init__ הסתיים בהצלחה")

    def load_teacher_angles_dict(self,folder_path ):
        teacher_folder_path = folder_path.replace("/student", "/teacher").replace("\\student", "\\teacher")
        angles_path = os.path.join(teacher_folder_path, "teacher_angles.json")

        if not os.path.exists(angles_path):
            print(f"[שגיאה] הקובץ לא נמצא: {angles_path}")
            return {}

        with open(angles_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # ודאי שהמפתחות הם מחרוזות של מספרים, אז נהפוך לאינטים (אם נוח לך כך)
        data = {int(k): v for k, v in data.items()}

        return data


    def save_keypoints(self, folder_path, new_keypoints, user_id, dance_number, frame_number, dancer_type):
        os.makedirs(folder_path, exist_ok=True)  # <-- הוסף שורה זו כדי לוודא שהתיקייה קיימת
        keypoints_path = os.path.join(folder_path, "keypoints.json")
        # אם הקובץ כבר קיים, טוענים את התוכן הקיים
        if os.path.exists(keypoints_path):
            with open(keypoints_path, 'r', encoding='utf-8') as f:
                existing = json.load(f)
        else:
            existing = {}

        # מעדכנים את המילון עם נקודות המפתח החדשות לפי מספר הפריים (מומרים למחרוזת כדי להתאים למפתח JSON)
        existing[frame_number] = new_keypoints

        # שומרים את המילון המעודכן חזרה לקובץ JSON
        with open(keypoints_path, 'w', encoding='utf-8') as f:
            json.dump(existing, f, ensure_ascii=False, indent=2)

        # שמירת הנתיב במסד הנתונים
        self.dances_collection.update_one(
            {"user_id": ObjectId(user_id), "dance_number": dance_number},
            {"$set": {f"keypoints_path_{dancer_type}": keypoints_path}}
        )

    def save_teacher_frame_angles(self, user_id, dance_number, folder_path, frame_number, frame_angles):
        file_path = os.path.join(folder_path, "teacher_angles.json")

        # טען קובץ קיים אם יש
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                all_angles = json.load(f)
        else:
            all_angles = {}

        # שמור את הזוויות של הפריים הספציפי
        all_angles[str(frame_number)] = frame_angles

        # כתיבה חזרה לקובץ
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(all_angles, f, ensure_ascii=False, indent=2)

        # שמירה חד־פעמית של הנתיב במסד הנתונים (אם לא נשמר כבר)
        self.dances_collection.update_one(
            {"user_id": ObjectId(user_id), "dance_number": dance_number},
            {"$set": {"angles_path_teacher": file_path}}
        )

    def save_video_file(self, user_id, dance_number, dancer_type, video_file):
        # שלב 1: שליפת שם המשתמש לפי user_id
        user_id = ObjectId(user_id)
        user = self.users_collection.find_one({"_id": user_id})
        if not user:
            raise ValueError("User not found")
        print(f" מצאנו משתמש: {user}")
        username = user["firstname"]

        # שלב 2: בניית הנתיב הפיזי
        folder_path = os.path.join("dances", f"{username}_{user_id}", str(dance_number), dancer_type)
        os.makedirs(folder_path, exist_ok=True)

        filename = f"{dancer_type}.mp4"
        save_path = os.path.join(folder_path, filename)
        video_file.save(save_path)

        # שלב 3: עדכון / יצירת מסמך ריקוד באוסף dances
        video_field = f"{dancer_type}_video_path"

        result = self.dances_collection.update_one(
            {
                "user_id": user_id,
                "dance_number": dance_number
            },
            {
                "$set": {
                    video_field: save_path,
                    "user_id": user_id,
                    "dance_number": dance_number
                }
            },
            upsert=True
        )
        print(f"🔍 מנסה לשמור ריקוד: user_id={user_id}, dance_number={dance_number}")

        return folder_path, save_path

    def get_last_dance(self, user_id):
        """מחזירה את הריקוד האחרון של המשתמש"""
        try:
            # בדיקה אם user_id כבר ObjectId
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            elif not isinstance(user_id, ObjectId):
                print(f"Invalid user_id type: {type(user_id)}")
                return None

            print(f"DEBUG: Searching for dances with user_id: {user_id}")

            # חיפוש הריקוד האחרון
            result = self.dances_collection.find_one(
                {"user_id": user_id},
                sort=[("dance_number", -1)]
            )

            print(f"DEBUG: Query result: {result}")
            return result

        except Exception as e:
            print(f"Error in get_last_dance: {e}")
            return None

    def get_accuracy_level(self, user_id, dance_number):
        pass


    def get_dance_by_number(self, user_id, dance_number):
    #    מחזירה ריקוד ספציפי לפי מספר
        user_id = ObjectId(user_id)
        return self.dances_collection.find_one({
            "user_id": user_id,
            "dance_number": dance_number
        })


    def update_student_video(self, dance_id, student_video_path):
        #מוסיפה סרטון תלמיד לריקוד קיים
        self.dances_collection.update_one(
            {"_id": dance_id},
            {"$set": {"videos.student": student_video_path}}
        )


    def create_new_dance(self, user_id, dance_number, teacher_video_path):
        #יוצרת ריקוד חדש עם סרטון מורה
        user_id = ObjectId(user_id)

        dance_data = {
            "user_id": user_id,
            "dance_number": dance_number,
            "videos": {
                "teacher": teacher_video_path
            },
            "created_at": datetime.utcnow(),
            "pickle_path": None  # יתעדכן מאוחר יותר
        }

        result = self.dances_collection.insert_one(dance_data)
        return result.inserted_id


    def load_keypoints_json(keypoints_path):
        with open(keypoints_path, 'r') as f:
            data = json.load(f)
            return data

    def save_frame_to_folder(self, frame, folder_path, frame_number):
        os.makedirs(folder_path, exist_ok=True)
        filename = f"{frame_number:04d}.jpg"
        full_path = os.path.join(folder_path, filename)
        image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        try:
            image.save(full_path)
            #print(f"✅ נשמר בהצלחה: {full_path}")
        except Exception as e:
            print(f" שגיאה בשמירה עם PIL: {e}")

    def save_frame_to_temp(self, frame, frame_number):
        filename = f"{frame_number:04d}.jpg"
        full_path = os.path.join(self.temp_dir, filename)
        try:
            image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            image.save(full_path)
            if image:
                print(f" פריים {frame_number} נשמר זמנית: {full_path}")
            else:
                print(f" כשל בשמירת פריים {frame_number}")
        except Exception as e:
            print(f" שגיאה בשמירה לתלמיד : {e}")






