import os
import csv
from .config import CSV_FILE, SKILLS_GAP_CSV
from .db import db_manager

class StorageManager:
    @staticmethod
    def save_skills_gap(data):
        # 1. Save to CSV (Legacy/Backup)
        file_exists = os.path.exists(SKILLS_GAP_CSV)
        headers = ["timestamp", "role", "company", "score", "missing_skills", "link"]
        
        with open(SKILLS_GAP_CSV, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            if not file_exists:
                writer.writeheader()
            writer.writerow(data)
            
        # 2. Save to DB
        db_manager.save_skills_gap(data)

    @staticmethod
    def save_match(data):
        # 1. Save to CSV (Legacy/Backup)
        file_exists = os.path.exists(CSV_FILE)
        headers = ["timestamp", "role", "company", "score", "suitable", "is_remote", "is_ai_company", "link", "reason", "cold_message"]
        
        with open(CSV_FILE, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            if not file_exists:
                writer.writeheader()
            writer.writerow(data)
            
        # 2. Save to DB
        db_manager.save_match(data)
