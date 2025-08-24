import os

from bson import ObjectId
from flask import Blueprint, request, jsonify, send_file
from DanceAnalysis.dance_analyzer import DanceAnalyzer
from DataBase.dance_manager import DanceManager
from DataBase.db_manager import DatabaseManager
server_video = Blueprint("server_video", __name__)

@server_video.route("/Upload", methods=["POST"])
def Upload():
    if 'video' not in request.files:
        return jsonify({"error": "לא התקבל קובץ"}), 400

    video = request.files['video']
    user_id = request.form.get("user_id")
    dancer_type = request.form.get("dancer_type")
    accuracy_level = request.form.get("accuracyLevel", "high")
    include_fingers = request.form.get("includeFingers") == "true"

    print("רמת דיוק:", accuracy_level)
    print("כולל אצבעות?", include_fingers)
    print(f"[DEBUG] video: {video}")
    print(f"[DEBUG] user_id: {user_id}")
    print(f"[DEBUG] dancer_type: {dancer_type}")

    if not user_id or user_id == "undefined" or user_id == "null":
        return jsonify({"error": "user_id לא תקין"}), 400

    if not user_id or not dancer_type:
        return jsonify({"error": "פרטים חסרים"}), 400

    try:
        print("DEBUG: לפני יצירת DanceManager")
        try:
            dance_manager = DanceManager()
            print("DEBUG: אחרי יצירת DanceManager - הצלחה")
        except Exception as e:
            print(f"DEBUG: שגיאה ביצירת DanceManager: {e}")
            import traceback
            print(f"DEBUG: traceback: {traceback.format_exc()}")
            raise

        print("DEBUG: לפני יצירת DanceAnalyzer")
        try:
            analyzer = DanceAnalyzer(dance_manager)
            print("DEBUG: אחרי יצירת DanceAnalyzer - הצלחה")
        except Exception as e:
            print(f"DEBUG: שגיאה ביצירת DanceAnalyzer: {e}")
            raise

        print("DEBUG: לפני קריאת process_dance_upload")
        try:
            finally_grade, marked_images = analyzer.process_dance_upload(user_id, dancer_type, video)
            print("DEBUG: אחרי קריאת process_dance_upload - הצלחה")
        except Exception as e:
            print(f"DEBUG: שגיאה ב-process_dance_upload: {e}")
            raise

        # אם זה מורה, נשלח הודעה מתאימה
        if dancer_type == "teacher":
            return jsonify({
                "message": "הווידאו של המורה נשמר בהצלחה",
                "marked_images": []
            }), 201

        # אחרת – תלמיד
        return jsonify({
            "message": finally_grade,
            "marked_images": marked_images,  # זה נשאר בדיוק כמו שהוא!
            "total_images": len(marked_images),  # הוסף רק את זה
            "batch_size": 5  # הוסף רק את זה - כמה תמונות להציג בכל פעם
        }), 201

    except Exception as e:
        print(f"Error in process_dance_upload: {str(e)}")
        import traceback
        print(f"Full traceback: {traceback.format_exc()}")
        return jsonify({"error": f"שגיאה בעיבוד הווידאו: {str(e)}"}), 500


