from DataBase.dance_manager import DatabaseManager
import mediapipe as mp
import cv2


class KeypointExtractor:

    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.db_manager = DatabaseManager()
        self.pose = self.mp_pose.Pose(static_image_mode=True)
        self.dic_student_keypoints = {}


    def calculate_neck_center(self, pose_landmarks):
        LEFT_SHOULDER = 11
        RIGHT_SHOULDER = 12

        left_shoulder = pose_landmarks.landmark[LEFT_SHOULDER]
        right_shoulder = pose_landmarks.landmark[RIGHT_SHOULDER]

        neck_x = (left_shoulder.x + right_shoulder.x) / 2
        neck_y = (left_shoulder.y + right_shoulder.y) / 2

        # בדיקה שהכתפיים נראות טוב
        if left_shoulder.visibility < 0.5 or right_shoulder.visibility < 0.5:
            return None

        return [neck_x, neck_y]

    def extract_keypoints_from_image(self, image):
        if image is None:
            return None

        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        keypoints = {}

        pose_results = self.pose.process(image_rgb)
        if pose_results.pose_landmarks:
            landmarks = pose_results.pose_landmarks.landmark

            # נקודות הגוף הבסיסיות
            keypoints["left_ear"] = [landmarks[7].x, landmarks[7].y]
            keypoints["right_ear"] = [landmarks[8].x, landmarks[8].y]
            keypoints["left_shoulder"] = [landmarks[11].x, landmarks[11].y]
            keypoints["right_shoulder"] = [landmarks[12].x, landmarks[12].y]
            keypoints["left_elbow"] = [landmarks[13].x, landmarks[13].y]
            keypoints["right_elbow"] = [landmarks[14].x, landmarks[14].y]
            keypoints["left_wrist"] = [landmarks[15].x, landmarks[15].y]
            keypoints["right_wrist"] = [landmarks[16].x, landmarks[16].y]
            keypoints["left_index"] = [landmarks[19].x, landmarks[19].y]
            keypoints["right_index"] = [landmarks[20].x, landmarks[20].y]
            keypoints["left_hip"] = [landmarks[23].x, landmarks[23].y]
            keypoints["right_hip"] = [landmarks[24].x, landmarks[24].y]
            keypoints["left_knee"] = [landmarks[25].x, landmarks[25].y]
            keypoints["right_knee"] = [landmarks[26].x, landmarks[26].y]
            keypoints["left_ankle"] = [landmarks[27].x, landmarks[27].y]
            keypoints["right_ankle"] = [landmarks[28].x, landmarks[28].y]
            keypoints["left_heel"] = [landmarks[29].x, landmarks[29].y]
            keypoints["right_heel"] = [landmarks[30].x, landmarks[30].y]
            keypoints["left_foot_index"] = [landmarks[31].x, landmarks[31].y]
            keypoints["right_foot_index"] = [landmarks[32].x, landmarks[32].y]


            neck_center = self.calculate_neck_center(pose_results.pose_landmarks)
            keypoints["neck_center"] = neck_center if neck_center else [0, 0]

        else:
            # אם אין זיהוי - מילון עם אפסים
            point_names = ["left_ear", "right_ear", "left_shoulder", "right_shoulder",
                           "left_elbow", "right_elbow", "left_wrist", "right_wrist",
                           "left_index", "right_index","left_hip", "right_hip", "left_knee", "right_knee",
                           "left_ankle", "right_ankle", "left_heel", "right_heel",
                           "left_foot_index", "right_foot_index", "neck_center"]

            keypoints = {name: [0, 0] for name in point_names}

        return keypoints