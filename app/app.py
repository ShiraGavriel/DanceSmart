from flask import Flask, send_file
from flask_cors import CORS
from DataBase.db_manager import DatabaseManager
from routes.server_video import server_video
from routes.server_personal import register_routes, server_personal
import os

# הגדרת Flask עם תיקיית static
app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)

# Blueprints
app.register_blueprint(server_video)
app.register_blueprint(server_personal)

db_manager = DatabaseManager()
db = db_manager.db

register_routes(app, db)

# וודא שתיקיית static קיימת
os.makedirs('static', exist_ok=True)
os.makedirs('static/wrong_frames', exist_ok=True)



@app.route("/static/wrong_frames/<user_id>/<filename>")
def serve_wrong_frame(user_id, filename):
    try:
        # רשימת נתיבים אפשריים לחיפוש התמונה
        possible_paths = [
            # נתיב רגיל
            os.path.join("static", "wrong_frames", user_id, filename),
            # נתיב מוחלט מהמקום הנוכחי
            os.path.abspath(os.path.join("static", "wrong_frames", user_id, filename)),
            # נתיב מתיקיית השרת
            os.path.join(os.path.dirname(__file__), "static", "wrong_frames", user_id, filename)
        ]

        file_path = None

        # בדוק בכל הנתיבים האפשריים
        for path in possible_paths:
            print(f"בודק נתיב: {path}")
            if os.path.exists(path):
                file_path = path
                print(f" נמצא! {path}")
                break
            else:
                print(f" לא נמצא: {path}")

        if file_path is None:
            print(f" תמונה לא נמצאה בשום מקום עבור {filename}")

            # הדפס את כל התיקיות הקיימות לדיבוג
            print("תיקיות קיימות:")
            for root, dirs, files in os.walk("."):
                if "wrong_frames" in root:
                    print(f"  {root}: {files}")

            return {"error": "תמונה לא נמצאה"}, 404

        file_size = os.path.getsize(file_path)
        print(f" מגיש תמונה: {file_path} (גודל: {file_size} bytes)")

        if file_size == 0:
            print(" קובץ ריק!")
            return {"error": "קובץ תמונה ריק"}, 404

        return send_file(file_path, mimetype='image/jpeg')

    except Exception as e:
        print(f" שגיאה בהגשת תמונה: {e}")
        import traceback
        print(f" traceback: {traceback.format_exc()}")
        return {"error": "שגיאה בטעינת תמונה"}, 500


# בדיקת תמונות למשתמש
@app.route("/debug/images/<user_id>")
def debug_images(user_id):
    try:
        # חפש את התיקיה בכמה מקומות
        possible_dirs = [
            os.path.join("static", "wrong_frames", user_id),
            os.path.abspath(os.path.join("static", "wrong_frames", user_id)),
            os.path.join(os.path.dirname(__file__), "static", "wrong_frames", user_id)
        ]

        for images_dir in possible_dirs:
            if os.path.exists(images_dir):
                files = os.listdir(images_dir)
                images = [f for f in files if f.endswith(('.jpg', '.jpeg', '.png'))]

                return {
                    "success": True,
                    "images": images,
                    "total": len(images),
                    "directory": images_dir
                }

        return {
            "error": "תיקיית תמונות לא נמצאה",
            "searched_paths": possible_dirs
        }

    except Exception as e:
        return {"error": str(e)}


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)