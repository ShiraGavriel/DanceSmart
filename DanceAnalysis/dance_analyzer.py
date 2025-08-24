import os
import cv2
from PIL import Image
from pip._internal.utils import temp_dir
from DanceAnalysis.keypoint_extractor import KeypointExtractor
from DataBase.dance_manager import DanceManager
from DanceAnalysis.comparison import Comparison

class DanceAnalyzer:

    def __init__(self, dance_manager=None):
        if dance_manager:
            self.dance_manager = dance_manager
        else:
            self.dance_manager = DanceManager()
        self.keypoint_extractor = KeypointExtractor()

    def process_dance_upload(self, user_id, dancer_type, video_file):
        print(f"i recived me check")
        try:
            dance_info = self.dance_manager.get_last_dance(user_id)
            print(f"DEBUG: dance_info = {dance_info}")

            if dancer_type == "teacher":
                if dance_info is None:
                    dance_number = 1
                    print("DEBUG: No previous dance found, starting with dance_number = 1")
                else:
                    dance_number = dance_info["dance_number"] + 1
            else:
                if dance_info is None:
                    raise ValueError("לא נמצא ריקוד קודם עבור תלמיד – חייב להיות לפחות ריקוד מורה אחד.")
                else:
                    dance_number = dance_info["dance_number"]

            print(f"DEBUG: Using dance_number = {dance_number}")

            folder_path, video_path = self.dance_manager.save_video_file(user_id, dance_number, dancer_type, video_file)

            finally_grade, marked_images = self.video_distribution(
                user_id, dance_number, video_path, folder_path, dancer_type, frame_skip=5)

            return finally_grade, marked_images


        except Exception as e:
            print(f"שגיאה בטיפול בריקוד: {e}")
            raise

    def video_distribution(self, user_id, dance_number, video_path, folder_path, dancer_type, frame_skip=5):

        self.comparison = Comparison(user_id, dance_number,self.dance_manager)
        frames_path = os.path.join(folder_path, "frames")

        if dancer_type == "student":
            self.comparison.dic_teacher = self.dance_manager.load_teacher_angles_dict(folder_path)

        if not os.path.exists(video_path):
            raise FileNotFoundError(f"קובץ הוידאו לא נמצא: {video_path}")

        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"לא ניתן לפתוח את הוידאו: {video_path}")

        frame_number = 0
        saved_frames = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_number % frame_skip == 0:
                frame_resized = cv2.resize(frame, (640, 360))

                # חילוץ נקודות מפתח
                keypoint = self.keypoint_extractor.extract_keypoints_from_image(frame)

                # שמירה של הנקודות
                self.dance_manager.save_keypoints(folder_path, keypoint, user_id, dance_number, saved_frames,
                                                  dancer_type)

                # חילוץ זוויות
                dic_angles = self.comparison.extracting_angles(keypoint)

                if dancer_type == "teacher":
                    self.dance_manager.save_teacher_frame_angles(user_id, dance_number, folder_path, saved_frames,
                                                                 dic_angles)
                    self.dance_manager.save_frame_to_folder(frame, frames_path, saved_frames)

                elif dancer_type == "student":
                    self.comparison.dic_student[saved_frames] = dic_angles
                    self.dance_manager.save_frame_to_temp(frame, saved_frames)

                saved_frames += 1

            frame_number += 1

        cap.release()

        if dancer_type == "student":
            marked_images = self.comparison.compare_skeletons(user_id)
            finally_grade = self.comparison.overall_average_calculation()
            return finally_grade, marked_images
        else:
         return None, None


