"""نظام الفترات الامتحانية.

يحتوي على:
- الفترات الزمنية الافتراضية
- إدارة الفترات والقاعات
"""

# الفترات الامتحانية الافتراضية
DEFAULT_PERIODS = [
    {"id": 1, "name": "الفترة الأولى", "start": "10:00", "end": "11:00"},
    {"id": 2, "name": "الفترة الثانية", "start": "13:00", "end": "14:00"},  # 1-2 PM
    {"id": 3, "name": "الفترة الثالثة", "start": "15:00", "end": "16:00"},  # 3-4 PM
]


def get_default_periods():
    """الحصول على الفترات الافتراضية."""
    return DEFAULT_PERIODS.copy()


def format_period_time(start: str, end: str) -> str:
    """تنسيق وقت الفترة للعرض."""
    return f"{start} - {end}"


def create_period(name: str, start: str, end: str) -> dict:
    """إنشاء فترة جديدة."""
    return {
        "name": name,
        "start": start,
        "end": end
    }


class ExamPeriod:
    """فترة امتحانية مع القاعات المرتبطة."""
    
    def __init__(self, name: str, start_time: str, end_time: str):
        self.name = name
        self.start_time = start_time
        self.end_time = end_time
        self.active_rooms = []  # قائمة معرفات القاعات النشطة في هذه الفترة
    
    def add_room(self, room_id: int):
        """إضافة قاعة لهذه الفترة."""
        if room_id not in self.active_rooms:
            self.active_rooms.append(room_id)
    
    def remove_room(self, room_id: int):
        """إزالة قاعة من هذه الفترة."""
        if room_id in self.active_rooms:
            self.active_rooms.remove(room_id)
    
    def get_time_label(self) -> str:
        """الحصول على نص وقت الفترة."""
        return f"{self.start_time} - {self.end_time}"
    
    def to_dict(self):
        """تحويل إلى قاموس."""
        return {
            "name": self.name,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "active_rooms": self.active_rooms
        }
    
    @staticmethod
    def from_dict(data: dict):
        """إنشاء من قاموس."""
        period = ExamPeriod(
            data["name"],
            data["start_time"],
            data["end_time"]
        )
        period.active_rooms = data.get("active_rooms", [])
        return period


class DailyExamSchedule:
    """جدول امتحانات يومي مع فترات متعددة."""
    
    def __init__(self, date):
        self.date = date
        self.periods = []  # قائمة ExamPeriod
    
    def add_period(self, period: ExamPeriod):
        """إضافة فترة امتحانية."""
        self.periods.append(period)
    
    def remove_period(self, index: int):
        """حذف فترة."""
        if 0 <= index < len(self.periods):
            del self.periods[index]
    
    def get_all_active_rooms(self) -> list:
        """الحصول على جميع القاعات النشطة في جميع الفترات."""
        all_rooms = []
        for period in self.periods:
            all_rooms.extend(period.active_rooms)
        return list(set(all_rooms))  # إزالة التكرار
    
    def to_dict(self):
        """تحويل إلى قاموس."""
        return {
            "date": self.date.strftime("%Y-%m-%d"),
            "periods": [p.to_dict() for p in self.periods]
        }
    
    @staticmethod
    def from_dict(data: dict):
        """إنشاء من قاموس."""
        from datetime import datetime
        date = datetime.strptime(data["date"], "%Y-%m-%d")
        schedule = DailyExamSchedule(date)
        for period_data in data.get("periods", []):
            schedule.add_period(ExamPeriod.from_dict(period_data))
        return schedule
