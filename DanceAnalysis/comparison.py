import math
import os
import cv2
from dtw import dtw
import shutil
from fastdtw import fastdtw
from scipy.spatial.distance import euclidean
from DataBase.dance_manager import DanceManager

class Comparison:

    def __init__(self,user_id,dance_number, dance_manager=None):
        if dance_manager:
            self.dance_manager = dance_manager
        else:
            self.dance_manager = DanceManager()
        self.dic_student = {}
        self.dic_teacher = {}
        self.grades_per_frame ={}
        self.all_grades = {}

    def compare_angles(self, angle1, angle2):
        if angle1 is None and angle2 is None:
            return 90
        elif angle1 is None or angle2 is None or angle1 == 0 or angle2 == 0:
            print(f" זווית לא תקינה - angle1: {angle1}, angle2: {angle2}")
            return 50
        else:
         diff = abs(angle1 - angle2)

         if diff <= 3:
             return 100
         elif diff <= 45:
             score = round(100 - (diff - 3) * 4)
             return max(score, 50)
         else:
             return 50

    def calculate_angle_between_points(self,p1, p2, p3):

        a = math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)
        b = math.sqrt((p2[0] - p3[0]) ** 2 + (p2[1] - p3[1]) ** 2)
        c = math.sqrt((p1[0] - p3[0]) ** 2 + (p1[1] - p3[1]) ** 2)
        cos_angle = (a ** 2 + b ** 2 - c ** 2) / (2 * a * b)

        cos_angle = max(-1, min(1, cos_angle))
        angle = math.degrees(math.acos(cos_angle))
        return angle

    def extracting_angles(self, keypoint):
        current_angles = {}

        # צוואר (כתף, מרכז צוואר, אוזן)
        left_point_neck = self.calculate_angle_between_points(
            keypoint["left_shoulder"],
            keypoint["neck_center"],
            keypoint["left_ear"]
        )
        current_angles["left_point_neck"] = left_point_neck

        # כתף ימין (אגן, כתף, מרפק)
        right_shoulder_angle = self.calculate_angle_between_points(
            keypoint["right_hip"],
            keypoint["right_shoulder"],
            keypoint["right_elbow"]
        )
        current_angles["right_shoulder_angle"] = right_shoulder_angle

        # כתף שמאל (אגן, כתף, מרפק)
        left_shoulder_angle = self.calculate_angle_between_points(
            keypoint["left_hip"],
            keypoint["left_shoulder"],
            keypoint["left_elbow"]
        )
        current_angles["left_shoulder_angle"] = left_shoulder_angle

        # מרפק ימין (כתף, מרפק, שורש כף היד)
        right_elbow_angle  = self.calculate_angle_between_points(
            keypoint["right_shoulder"],
            keypoint["right_elbow"],
            keypoint["right_wrist"]
        )
        current_angles["right_elbow_angle"] = right_elbow_angle

        # מרפק שמאל (כתף, מרפק, שורש כף היד)
        left_elbow_angle   = self.calculate_angle_between_points(
            keypoint["left_shoulder"],
            keypoint["left_elbow"],
            keypoint["left_wrist"]
        )
        current_angles["left_elbow_angle"] = left_elbow_angle

        # שורש כף יד ימין (מרפק, שורש כף יד, אצבע)
        right_wrist_angle = self.calculate_angle_between_points(
            keypoint["right_elbow"],
            keypoint["right_wrist"],
            keypoint["right_index"]
        )
        current_angles["right_wrist_angle"] = right_wrist_angle

        # שורש כף יד שמאל (מרפק, שורש כף יד, אצבע)
        left_wrist_angle = self.calculate_angle_between_points(
            keypoint["left_elbow"],
            keypoint["left_wrist"],
            keypoint["left_index"]
        )
        current_angles["left_wrist_angle"] = left_wrist_angle

        # אגן ימין (כתף, ירך, ברך)
        right_hip_angle = self.calculate_angle_between_points(
            keypoint["right_shoulder"],
            keypoint["right_hip"],
            keypoint["right_knee"]
        )
        current_angles["right_hip_angle"] = right_hip_angle

        # אגן שמאל (כתף, ירך, ברך)
        left_hip_angle = self.calculate_angle_between_points(
            keypoint["left_shoulder"],
            keypoint["left_hip"],
            keypoint["left_knee"]
        )
        current_angles["left_hip_angle"] = left_hip_angle

        #  אגן (ברך ימין, ירך ימין, ירך שמאל)
        pelvis_right_angle = self.calculate_angle_between_points(
            keypoint["right_knee"],
            keypoint["right_hip"],
            keypoint["left_hip"]
        )
        current_angles["pelvis_right_angle"] = pelvis_right_angle

        # אגן שמאל (ברך שמאל, ירך שמאל, ירך ימין)
        pelvis_left_angle = self.calculate_angle_between_points(
            keypoint["left_knee"],
            keypoint["left_hip"],
            keypoint["right_hip"]
        )
        current_angles["pelvis_left_angle"] = pelvis_left_angle

        # ברך ימנית (ירך, ברך, קרסול)
        right_knee_angle = self.calculate_angle_between_points(
            keypoint["right_hip"],
            keypoint["right_knee"],
            keypoint["right_ankle"]
        )
        current_angles["right_knee_angle"] = right_knee_angle

        # ברך שמאל (ירך, ברך, קרסול)
        left_knee_angle = self.calculate_angle_between_points(
            keypoint["left_hip"],
            keypoint["left_knee"],
            keypoint["left_ankle"]
        )
        current_angles["left_knee_angle"] = left_knee_angle


        # קרסול ימין (ברך, קרסול, אצבע רגל)
        right_ankle_angle = self.calculate_angle_between_points(
            keypoint["right_knee"],
            keypoint["right_ankle"],
            keypoint["right_foot_index"]
        )
        current_angles["right_ankle_angle"] = right_ankle_angle

        # קרסול שמאל (ברך, קרסול, אצבע רגל)
        left_ankle_angle = self.calculate_angle_between_points(
            keypoint["left_knee"],
            keypoint["left_ankle"],
            keypoint["left_foot_index"]
        )
        current_angles["left_ankle_angle"] = left_ankle_angle

        return current_angles

    def calculate_average_frame(self, frame_grades):
        if not frame_grades:
            return 0
        total = sum(frame_grades.values())
        return round(total / len(frame_grades), 2)

    def overall_average_calculation(self):
        if not self.all_grades:
            return 0

        total = sum(self.all_grades.values())
        count = len(self.all_grades)
        return round(total / count, 2)


    def found_frame_by_dtw(self):
        teacher_sequence = [[frame_data[key] for key in sorted(frame_data.keys())] for frame_data in
                            self.dic_teacher.values()]
        student_sequence = [[frame_data[key] for key in sorted(frame_data.keys())] for frame_data in
                            self.dic_student.values()]

        distance, path = fastdtw(student_sequence, teacher_sequence, dist=euclidean)

        dtw_path = path

        return dtw_path, distance


    def managing_incorrect_frames(self):

        errors_to_display = sorted(self.all_grades.items(), key=lambda x: x[1])[:10]
        errors_to_display = sorted(errors_to_display, key=lambda x: x[0])
        return errors_to_display

    def compare_skeletons(self, user_id):
        dtw_path, total_distance = self.found_frame_by_dtw()

        for frame_student, frame_teacher in dtw_path:
            student_angles = self.dic_student[frame_student]
            teacher_angles = self.dic_teacher[frame_teacher]

            self.grades_per_frame[frame_student] = {}

            for joint_name in teacher_angles:
                if joint_name in student_angles:
                    score = self.compare_angles(teacher_angles[joint_name], student_angles[joint_name])
                    self.grades_per_frame[frame_student][joint_name] = score
            self.all_grades[frame_student] = self.calculate_average_frame(self.grades_per_frame[frame_student])

        marked_images= self.display_management(user_id)
        self.grades_per_frame = {}

        return marked_images

    def display_management(self, user_id):
        display_frames = self.managing_incorrect_frames()
        image_urls = []

        for frame_number, _ in display_frames:
            frame_filename = f"{frame_number:04d}.jpg"
            frame_path = os.path.join(self.dance_manager.temp_dir, frame_filename)

            if os.path.exists(frame_path):
                current_dir = os.getcwd()
                if "app" in current_dir:
                    static_save_dir = os.path.join("static", "wrong_frames", str(user_id))
                else:
                    static_save_dir = os.path.join("app", "static", "wrong_frames", str(user_id))

                os.makedirs(static_save_dir, exist_ok=True)

                original_filename = f"error_frame_{frame_filename}"
                original_path = os.path.join(static_save_dir, original_filename)

                try:
                    shutil.copy2(frame_path, original_path)
                    full_url = f"http://localhost:5000/static/wrong_frames/{user_id}/{original_filename}"
                    image_urls.append(full_url)
                except Exception as e:
                    print(f" שגיאה בהעתקת פריים {frame_number}: {e}")

        return image_urls














