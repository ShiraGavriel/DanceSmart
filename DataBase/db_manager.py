# database_manager.py
from pymongo import MongoClient


class DatabaseManager:
    def __init__(self):
        self.client = MongoClient("mongodb://localhost:27017/")
        self.db = self.client["Dance_smart_DB"]


    def close_connection(self):
        self.client.close()
