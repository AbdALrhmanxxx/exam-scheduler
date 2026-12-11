"""إدارة القاعات والمخزون الأساسي للنظام.

يحتوي هذا الملف على:
- قائمة القاعات الرئيسية (15 قاعة)
- وظائف لإدارة القاعات النشطة
"""

# القاعات الأساسية - مخزون النظام
DEFAULT_ROOMS = [
    {"id": 1, "name": "قاعة 1", "capacity": 15, "default_monitors": 1},
    {"id": 2, "name": "قاعة 2", "capacity": 50, "default_monitors": 2},
    {"id": 3, "name": "قاعة 3", "capacity": 15, "default_monitors": 1},
    {"id": 4, "name": "قاعة 4", "capacity": 50, "default_monitors": 2},
    {"id": 5, "name": "قاعة 5", "capacity": 20, "default_monitors": 1},
    {"id": 6, "name": "قاعة 6", "capacity": 20, "default_monitors": 1},
    {"id": 7, "name": "قاعة 7", "capacity": 20, "default_monitors": 1},
    {"id": 8, "name": "قاعة 8", "capacity": 20, "default_monitors": 1},
    {"id": 9, "name": "قاعة 9", "capacity": 20, "default_monitors": 1},
    {"id": 10, "name": "قاعة 10", "capacity": 30, "default_monitors": 1},
    {"id": 11, "name": "قاعة 11", "capacity": 30, "default_monitors": 1},
    {"id": 12, "name": "قاعة 12", "capacity": 30, "default_monitors": 1},
    {"id": 13, "name": "قاعة 13", "capacity": 30, "default_monitors": 1},
    {"id": 14, "name": "قاعة 14", "capacity": 30, "default_monitors": 1},
    {"id": 15, "name": "قاعة 15", "capacity": 100, "default_monitors": 4},
]


def get_all_rooms():
    """إرجاع قائمة جميع القاعات المتاحة في النظام."""
    return DEFAULT_ROOMS.copy()


def get_room_by_id(room_id):
    """إرجاع معلومات قاعة محددة بناءً على معرفها."""
    for room in DEFAULT_ROOMS:
        if room["id"] == room_id:
            return room.copy()
    return None


def get_recommended_monitors(room_type):
    """إرجاع العدد الموصى به من المراقبين بناءً على نوع القاعة."""
    recommendations = {
        "صغيرة": 1,
        "متوسطة": 2,
        "كبيرة": 3,
        "كبيرة جداً": 4,
    }
    return recommendations.get(room_type, 1)


def validate_room_assignment(room, chief, secretary, monitors):
    """التحقق من صحة توزيع الأدوار في القاعة.
    
    Args:
        room: معلومات القاعة
        chief: اسم رئيس القاعة (يجب أن يكون دكتور)
        secretary: اسم أمين السر
        monitors: قائمة أسماء المراقبين
    
    Returns:
        tuple: (is_valid, error_message)
    """
    # التحقق من وجود رئيس قاعة
    if not chief or not chief.strip():
        return False, "يجب تحديد رئيس قاعة لكل قاعة"
    
    # التحقق من وجود أمين سر
    if not secretary or not secretary.strip():
        return False, "يجب تحديد أمين سر لكل قاعة"
    
    # التحقق من عدم تكرار نفس الشخص في أكثر من دور
    assigned = [chief, secretary] + [m for m in monitors if m and m.strip()]
    if len(assigned) != len(set(assigned)):
        return False, "لا يمكن تعيين نفس الشخص لأكثر من دور في نفس القاعة"
    
    return True, ""


def create_room_config(room_id, monitors_count=None):
    """إنشاء تكوين قاعة مع عدد المراقبين المطلوب.
    
    Args:
        room_id: معرف القاعة
        monitors_count: عدد المراقبين (إذا لم يحدد، يتم استخدام العدد الموصى به)
    
    Returns:
        dict: تكوين القاعة
    """
    room = get_room_by_id(room_id)
    if not room:
        return None
    
    if monitors_count is None:
        monitors_count = get_recommended_monitors(room["type"])
    
    return {
        "room": room,
        "monitors_count": monitors_count,
        "chief": None,
        "secretary": None,
        "monitors": []
    }
