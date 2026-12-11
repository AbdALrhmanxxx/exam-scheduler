"""Backend API for Eel - Exposes Python functions to JavaScript.

This module bridges the web UI with the existing Python scheduling logic.
"""
import eel
import os
import sys
import json
import random
import pandas as pd
from collections import defaultdict
from datetime import datetime
from tkinter import Tk, filedialog

# Add app directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.rooms import get_room_by_id
from app.periods import get_default_periods
from app.data_new import clean_staff_dataframe
from app.exporter import save_output_df

# Config file path
# Config file path handling
if getattr(sys, 'frozen', False):
    # If running as compiled exe, use the directory of the executable
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # If running as script, use the script's directory
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(BASE_DIR, 'app_config.json')

# Default configuration
DEFAULT_CONFIG = {
    "rooms": [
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
    ],
    "operation_mode": "doctors_and_employees",  # "doctors_only" or "doctors_and_employees"
    "chief_qualification_required": False,  # If True, only "بورد" can be chief (doctors_only mode)
}

# Global state storage
app_state = {
    "doctors_df": None,
    "employees_df": None,
    "doctors_path": None,
    "employees_path": None,
    "output_df": None,
    "periods_data": [],
    "config": None
}


def load_config():
    """Load configuration from file or use defaults."""
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                # Merge with defaults for any missing keys
                for key in DEFAULT_CONFIG:
                    if key not in config:
                        config[key] = DEFAULT_CONFIG[key]
                return config
    except Exception as e:
        print(f"Error loading config: {e}")
    return DEFAULT_CONFIG.copy()


def save_config(config):
    """Save configuration to file."""
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"Error saving config: {e}")
        return False


# Initialize config
app_state["config"] = load_config()


# ==================== Configuration API ====================

@eel.expose
def get_config():
    """Get current configuration."""
    return app_state["config"]


@eel.expose
def save_app_config(config):
    """Save application configuration."""
    app_state["config"] = config
    success = save_config(config)
    return {"success": success}


@eel.expose
def get_operation_mode():
    """Get current operation mode."""
    return app_state["config"].get("operation_mode", "doctors_and_employees")


@eel.expose
def set_operation_mode(mode):
    """Set operation mode.
    
    Args:
        mode: "doctors_only" or "doctors_and_employees"
    """
    app_state["config"]["operation_mode"] = mode
    # Auto-set chief qualification requirement
    if mode == "doctors_only":
        app_state["config"]["chief_qualification_required"] = True
    else:
        app_state["config"]["chief_qualification_required"] = False
    save_config(app_state["config"])
    return {"success": True, "mode": mode}


@eel.expose
def get_chief_qualification_required():
    """Check if board qualification is required for room chief."""
    return app_state["config"].get("chief_qualification_required", False)


@eel.expose
def set_chief_qualification_required(required):
    """Set whether board qualification is required for room chief."""
    app_state["config"]["chief_qualification_required"] = required
    save_config(app_state["config"])
    return {"success": True}


# ==================== Rooms Management API ====================

@eel.expose
def get_rooms():
    """Get all configured rooms."""
    return app_state["config"].get("rooms", DEFAULT_CONFIG["rooms"])


@eel.expose
def add_room(name, capacity, default_monitors=1):
    """Add a new room.
    
    Args:
        name: Room name
        capacity: Room capacity
        default_monitors: Default number of monitors
    """
    rooms = app_state["config"].get("rooms", [])
    
    # Generate new ID
    max_id = max([r["id"] for r in rooms], default=0)
    new_id = max_id + 1
    
    new_room = {
        "id": new_id,
        "name": name,
        "capacity": capacity,
        "default_monitors": default_monitors
    }
    
    rooms.append(new_room)
    app_state["config"]["rooms"] = rooms
    save_config(app_state["config"])
    
    return {"success": True, "room": new_room}


@eel.expose
def update_room(room_id, name, capacity, default_monitors):
    """Update an existing room.
    
    Args:
        room_id: ID of room to update
        name: New name
        capacity: New capacity
        default_monitors: New default monitors count
    """
    rooms = app_state["config"].get("rooms", [])
    
    for room in rooms:
        if room["id"] == room_id:
            room["name"] = name
            room["capacity"] = capacity
            room["default_monitors"] = default_monitors
            break
    
    app_state["config"]["rooms"] = rooms
    save_config(app_state["config"])
    
    return {"success": True}


@eel.expose
def delete_room(room_id):
    """Delete a room.
    
    Args:
        room_id: ID of room to delete
    """
    rooms = app_state["config"].get("rooms", [])
    rooms = [r for r in rooms if r["id"] != room_id]
    
    app_state["config"]["rooms"] = rooms
    save_config(app_state["config"])
    
    return {"success": True}


@eel.expose
def reset_rooms_to_default():
    """Reset rooms to default configuration."""
    app_state["config"]["rooms"] = DEFAULT_CONFIG["rooms"].copy()
    save_config(app_state["config"])
    return {"success": True, "rooms": app_state["config"]["rooms"]}


# ==================== File Operations API ====================

@eel.expose
def get_periods():
    """Get default exam periods."""
    periods = get_default_periods()
    return periods


@eel.expose
def open_file_dialog(file_type="excel"):
    """Open native file dialog to select a file.
    
    Args:
        file_type: Type of file to filter ("excel", "save_excel")
    
    Returns:
        Selected file path or empty string if cancelled
    """
    root = Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    
    if file_type == "excel":
        file_path = filedialog.askopenfilename(
            title="اختر ملف Excel",
            filetypes=[("Excel Files", "*.xlsx *.xls"), ("All Files", "*.*")]
        )
    elif file_type == "save_excel":
        file_path = filedialog.asksaveasfilename(
            title="حفظ الجدول",
            defaultextension=".xlsx",
            filetypes=[("Excel Files", "*.xlsx"), ("All Files", "*.*")],
            initialfile="room_schedule.xlsx"
        )
    else:
        file_path = filedialog.askopenfilename()
    
    root.destroy()
    return file_path if file_path else ""


@eel.expose
def load_doctors_file(file_path):
    """Load and parse doctors Excel file.
    
    Args:
        file_path: Path to the Excel file
    
    Returns:
        dict with success status, count, and filename
    """
    try:
        df = pd.read_excel(file_path)
        app_state["doctors_df"] = clean_staff_dataframe(df, file_path, 'doctors')
        app_state["doctors_path"] = file_path
        
        count = len(app_state["doctors_df"])
        filename = os.path.basename(file_path)
        
        return {
            "success": True,
            "count": count,
            "filename": filename,
            "message": f"تم تحميل {count} دكتور"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"فشل تحميل الملف: {str(e)}"
        }


@eel.expose
def load_employees_file(file_path):
    """Load and parse employees Excel file.
    
    Args:
        file_path: Path to the Excel file
    
    Returns:
        dict with success status, count, and filename
    """
    try:
        df = pd.read_excel(file_path)
        app_state["employees_df"] = clean_staff_dataframe(df, file_path, 'employees')
        app_state["employees_path"] = file_path
        
        count = len(app_state["employees_df"])
        filename = os.path.basename(file_path)
        
        return {
            "success": True,
            "count": count,
            "filename": filename,
            "message": f"تم تحميل {count} موظف"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"فشل تحميل الملف: {str(e)}"
        }


@eel.expose
def check_files_loaded():
    """Check if both doctors and employees files are loaded."""
    mode = app_state["config"].get("operation_mode", "doctors_and_employees")
    
    doctors_loaded = app_state["doctors_df"] is not None
    employees_loaded = app_state["employees_df"] is not None
    
    if mode == "doctors_only":
        # Only doctors needed
        return {
            "doctors_loaded": doctors_loaded,
            "employees_loaded": True,  # Not needed in this mode
            "both_loaded": doctors_loaded
        }
    else:
        return {
            "doctors_loaded": doctors_loaded,
            "employees_loaded": employees_loaded,
            "both_loaded": doctors_loaded and employees_loaded
        }


@eel.expose
def save_periods_data(periods_data):
    """Save periods data with room selections.
    
    Args:
        periods_data: List of period objects with rooms
    """
    app_state["periods_data"] = periods_data
    return {"success": True}


@eel.expose
def get_saved_periods_data():
    """Get previously saved periods data."""
    return app_state["periods_data"]


# ==================== Schedule Generation API ====================

def is_doctor_available_on_day(doctor_row, date):
    """Check if doctor is available on the specified day."""
    if 'يوم الدوام' not in doctor_row or pd.isna(doctor_row.get('يوم الدوام')):
        return True
    
    day_names = {
        0: 'الاثنين',
        1: 'الثلاثاء',
        2: 'الأربعاء',
        3: 'الخميس',
        4: 'الجمعة',
        5: 'السبت',
        6: 'الأحد'
    }
    
    current_day = day_names.get(date.weekday(), '')
    doctor_work_day = str(doctor_row['يوم الدوام']).strip()
    
    return current_day == doctor_work_day


# أقصى عدد مناوبات للشخص الواحد في اليوم عبر كل الفترات
MAX_SHIFTS_PER_DAY = 2
# أولوية رئاسة القاعة حسب المؤهل (الأعلى أولاً)
CHIEF_PRIORITY = ["دكتوراه", "بورد", "ماجستير"]
# النص الذي يظهر في الجدول مكان الخانة التي لم يتوفر لها أحد
MISSING_NAME = "⚠ ناقص"


def generate_schedule_internal(doctors_df, employees_df, room_configs, selected_date, period_info, operation_mode, chief_qual_required, usage_count):
    """Generate the schedule of one period.
    
    Args:
        doctors_df: DataFrame of doctors
        employees_df: DataFrame of employees (can be None for doctors_only mode)
        room_configs: List of room configurations
        selected_date: Date for the schedule
        period_info: Period information dict
        operation_mode: "doctors_only" or "doctors_and_employees"
        chief_qual_required: If True, only "بورد" can be chief
        usage_count: shifts per name so far today, shared between periods (updated here)
    
    Returns:
        (DataFrame, list of shortage messages)
    """
    doctors_only = operation_mode == "doctors_only"
    
    # Filter doctors by work day
    doctors = [
        row for row in doctors_df.to_dict('records')
        if is_doctor_available_on_day(row, selected_date)
    ]
    employees = [] if doctors_only or employees_df is None else employees_df.to_dict('records')
    
    # الخلط يجعل الاختيار عشوائياً بين المتساويين
    random.shuffle(doctors)
    random.shuffle(employees)
    
    assigned_names = set()  # لا يتكرر الشخص داخل نفس الفترة
    department_usage = defaultdict(int)  # (room_id, department)
    
    date_str = selected_date.strftime("%Y-%m-%d")
    period_name = period_info.get("name", "") if period_info else ""
    period_time = period_info.get("time", "") if period_info else ""
    
    rows = []
    missing = defaultdict(list)  # room name -> missing roles
    
    def chief_rank(doctor):
        qualification = str(doctor.get('المؤهل العلمي', ''))
        if chief_qual_required:
            return 0 if 'بورد' in qualification else 1
        for rank, title in enumerate(CHIEF_PRIORITY):
            if title in qualification:
                return rank
        return len(CHIEF_PRIORITY)
    
    def pick(candidates, sort_key, is_eligible=lambda person: True):
        free = [
            person for person in candidates
            if person['الاسم'] not in assigned_names
            and usage_count[person['الاسم']] < MAX_SHIFTS_PER_DAY
            and is_eligible(person)
        ]
        if not free:
            return None
        person = min(free, key=sort_key)
        assigned_names.add(person['الاسم'])
        usage_count[person['الاسم']] += 1
        return person
    
    def add_row(room_name, role, name, qualification="", staff_type="", department=""):
        rows.append({
            "التاريخ": date_str,
            "الفترة": period_name,
            "الوقت": period_time,
            "القاعة": room_name,
            "الاسم": name,
            "المؤهل العلمي": qualification,
            "النوع": staff_type,
            "القسم": department,
            "المنصب": role
        })
    
    def add_missing(room_name, role):
        add_row(room_name, role, MISSING_NAME)
        missing[room_name].append(role)
    
    def assign_support(room, role):
        """Assign a secretary or a monitor."""
        if doctors_only:
            # نترك الأعلى مؤهلاً لرئاسة القاعات
            person = pick(doctors, lambda d: (-chief_rank(d), usage_count[d['الاسم']]))
            if person:
                add_row(room["name"], role, person['الاسم'], person.get('المؤهل العلمي', ''), "دكتور")
                return
        else:
            person = pick(
                employees,
                lambda e: usage_count[e['الاسم']],
                lambda e: department_usage[(room["id"], e.get('القسم', 'عام'))] < 2
            )
            if person:
                department = person.get('القسم', 'عام')
                department_usage[(room["id"], department)] += 1
                add_row(room["name"], role, person['الاسم'], "", "موظف", department)
                return
        add_missing(room["name"], role)
    
    # 1. رؤساء كل القاعات أولاً حتى لا يُستهلك المؤهلون في الأدوار الأخرى
    for config in room_configs:
        room_name = config["room"]["name"]
        chief = pick(
            doctors,
            lambda d: (chief_rank(d), usage_count[d['الاسم']]),
            lambda d: not chief_qual_required or chief_rank(d) == 0
        )
        if chief:
            add_row(room_name, "رئيس قاعة", chief['الاسم'], chief.get('المؤهل العلمي', ''), "دكتور")
        else:
            add_missing(room_name, "رئيس قاعة")
    
    # 2. أمين السر ثم المراقبين
    for config in room_configs:
        assign_support(config["room"], "أمين سر")
        for _ in range(config["monitors_count"]):
            assign_support(config["room"], "مراقب")
    
    shortages = []
    for room_name, roles in missing.items():
        parts = [
            f"{role} ({roles.count(role)})" if roles.count(role) > 1 else role
            for role in dict.fromkeys(roles)
        ]
        shortages.append(f"{period_name} - {room_name}: {'، '.join(parts)}")
    
    return pd.DataFrame(rows), shortages


@eel.expose
def generate_schedule(date_str, periods_data):
    """Generate the schedule based on selected date and periods.
    
    Args:
        date_str: Date string in format "YYYY-MM-DD"
        periods_data: List of period objects with room configurations
    
    Returns:
        dict with success status and schedule info
    """
    try:
        operation_mode = app_state["config"].get("operation_mode", "doctors_and_employees")
        chief_qual_required = app_state["config"].get("chief_qualification_required", False)
        rooms_config = app_state["config"].get("rooms", [])
        
        if app_state["doctors_df"] is None:
            return {
                "success": False,
                "message": "يجب تحميل ملف الدكاترة أولاً"
            }
        
        if operation_mode == "doctors_and_employees" and app_state["employees_df"] is None:
            return {
                "success": False,
                "message": "يجب تحميل ملف الموظفين أولاً"
            }
        
        if not periods_data:
            return {
                "success": False,
                "message": "يجب اختيار الفترات والقاعات أولاً"
            }
        
        # Validate each period has rooms
        for period in periods_data:
            if not period.get('rooms') or len(period['rooms']) == 0:
                return {
                    "success": False,
                    "message": f"الفترة '{period['name']}' لا تحتوي على قاعات!"
                }
        
        # Parse date
        selected_date = datetime.strptime(date_str, "%Y-%m-%d")
        
        # Generate schedule for all periods
        all_schedules = []
        all_shortages = []
        usage_count = defaultdict(int)  # مشترك بين كل فترات اليوم
        for period in periods_data:
            # Build room_configs list from config rooms
            room_configs = []
            for room_id_str, monitors_count in period['rooms'].items():
                room_id = int(room_id_str)
                # Find room in config
                room = None
                for r in rooms_config:
                    if r["id"] == room_id:
                        room = r
                        break
                
                if room:
                    room_configs.append({
                        "room": room,
                        "monitors_count": monitors_count
                    })
            
            period_info = {
                "name": period["name"],
                "time": f"{period['start']} - {period['end']}"
            }
            
            schedule_df, shortages = generate_schedule_internal(
                doctors_df=app_state["doctors_df"],
                employees_df=app_state["employees_df"],
                room_configs=room_configs,
                selected_date=selected_date,
                period_info=period_info,
                operation_mode=operation_mode,
                chief_qual_required=chief_qual_required,
                usage_count=usage_count
            )
            all_shortages.extend(shortages)
            
            if schedule_df is not None and not schedule_df.empty:
                all_schedules.append(schedule_df)
        
        combined_df = pd.concat(all_schedules, ignore_index=True) if all_schedules else None
        total_assignments = 0 if combined_df is None else int((combined_df["الاسم"] != MISSING_NAME).sum())
        
        if total_assignments:
            app_state["output_df"] = combined_df
            
            mode_text = "دكاترة فقط" if operation_mode == "doctors_only" else "دكاترة وموظفين"
            
            return {
                "success": True,
                "periods_count": len(periods_data),
                "total_assignments": total_assignments,
                "missing_count": len(combined_df) - total_assignments,
                "shortages": all_shortages,
                "message": f"تم توليد الجدول بنجاح! ({mode_text})\nعدد الفترات: {len(periods_data)}\nإجمالي التعيينات: {total_assignments}"
            }
        else:
            app_state["output_df"] = None
            return {
                "success": False,
                "message": "فشل في توليد الجدول - تأكد من توفر عدد كافٍ من الدكاترة"
            }
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "message": f"حدث خطأ: {str(e)}"
        }


@eel.expose
def export_schedule(file_path):
    """Export the generated schedule to Excel.
    
    Args:
        file_path: Path to save the Excel file
    
    Returns:
        dict with success status
    """
    try:
        if app_state["output_df"] is None or app_state["output_df"].empty:
            return {
                "success": False,
                "message": "لا يوجد جدول لتصديره!"
            }
        
        save_output_df(app_state["output_df"], file_path, export_sheets=False)
        
        return {
            "success": True,
            "filename": os.path.basename(file_path),
            "message": f"تم حفظ الجدول: {os.path.basename(file_path)}"
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"فشل التصدير: {str(e)}"
        }


@eel.expose
def has_schedule():
    """Check if a schedule has been generated."""
    return app_state["output_df"] is not None and not app_state["output_df"].empty


@eel.expose
def get_app_info():
    """Get application information."""
    return {
        "name": "نظام إدارة القاعات وجدولة المناوبات",
        "version": "3.0",
        "description": "نظام متطور لإدارة القاعات وتوزيع الأدوار الوظيفية"
    }
