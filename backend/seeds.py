import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import datetime, timezone, timedelta
from app.database import SessionLocal, engine
from app.models import Base, Room
from app.services.priority import calculate_priority

Base.metadata.create_all(bind=engine)

def seed():
    db = SessionLocal()
    try:
        if db.query(Room).count() > 0:
            print("データは既に存在します。スキップします。")
            return

        now = datetime.now(timezone.utc)
        yesterday = now - timedelta(hours=2)
        soon = now.replace(hour=10, minute=0, second=0, microsecond=0)

        rooms_data = [
            {"room_number": "101", "floor": 1, "room_type": "single", "status": "vacant", "is_vip": True,  "is_stay": False, "checkout_time": yesterday},
            {"room_number": "102", "floor": 1, "room_type": "double", "status": "vacant", "is_vip": False, "is_stay": False, "checkout_time": soon},
            {"room_number": "103", "floor": 1, "room_type": "single", "status": "occupied","is_vip": False, "is_stay": True,  "checkout_time": None},
            {"room_number": "201", "floor": 2, "room_type": "double", "status": "vacant", "is_vip": False, "is_stay": False, "checkout_time": yesterday},
            {"room_number": "202", "floor": 2, "room_type": "suite",  "status": "vacant", "is_vip": True,  "is_stay": False, "checkout_time": soon},
            {"room_number": "203", "floor": 2, "room_type": "single", "status": "cleaning","is_vip": False, "is_stay": False, "checkout_time": None},
            {"room_number": "301", "floor": 3, "room_type": "single", "status": "vacant", "is_vip": False, "is_stay": False, "checkout_time": yesterday},
            {"room_number": "302", "floor": 3, "room_type": "double", "status": "inspected","is_vip": False,"is_stay": False, "checkout_time": None},
            {"room_number": "303", "floor": 3, "room_type": "suite",  "status": "out_of_order","is_vip": False,"is_stay": False,"checkout_time": None},
            {"room_number": "401", "floor": 4, "room_type": "suite",  "status": "vacant", "is_vip": True,  "is_stay": False, "checkout_time": soon},
        ]

        for data in rooms_data:
            room = Room(**data)
            room.priority_score = calculate_priority(room)
            db.add(room)

        db.commit()
        print(f"{len(rooms_data)}部屋のダミーデータを投入しました。")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
