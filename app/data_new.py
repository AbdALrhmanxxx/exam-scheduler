"""معالجة البيانات للنظام الجديد - دكاترة وموظفين.

Functions:
- clean_staff_dataframe: تنظيف بيانات الموظفين/الدكاترة
- assign_roles_to_rooms: توزيع الأدوار على القاعات
- generate_daily_schedule: إنشاء جدول يومي للقاعات
"""
from datetime import datetime
import pandas as pd
import random
from collections import defaultdict


def is_doctor_available_on_day(doctor_row, date):
    """التحقق من توفر الدكتور في يوم معين.
    
    Args:
        doctor_row: صف بيانات الدكتور من DataFrame
        date: التاريخ المطلوب (datetime object)
    
    Returns:
        True إذا كان الدكتور متاحاً في هذا اليوم
    """
    # إذا لم يكن هناك عمود يوم الدوام، الدكتور متاح دائماً
    if 'يوم الدوام' not in doctor_row or pd.isna(doctor_row.get('يوم الدوام')):
        return True
    
    # تحويل يوم الأسبوع من التاريخ إلى اسم اليوم بالعربي
    # weekday(): 0=Monday, 1=Tuesday, 2=Wednesday, 3=Thursday, 4=Friday, 5=Saturday, 6=Sunday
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


def clean_staff_dataframe(df: pd.DataFrame, file_path: str, staff_type: str = 'doctors') -> pd.DataFrame:
    """تنظيف ملف البيانات للموظفين أو الدكاترة.
    
    Args:
        df: DataFrame من Excel
        file_path: مسار الملف
        staff_type: نوع الموظفين ('doctors' أو 'employees')
    
    Returns:
        DataFrame منظم مع الأعمدة المطلوبة
    
    ملاحظة: 
    - الدكاترة: يتم فلترتهم حسب يوم الدوام (عمود "يوم الدوام" في ملف Excel)
    - الموظفين: الكل متاح من الجمعة إلى الثلاثاء (بدون فلترة)
    """
    try:
        cols = [c.strip() for c in df.columns]
        df.columns = cols
    except Exception:
        pass

    col_map = {}
    for c in list(df.columns):
        cn = str(c)
        if 'اسم' in cn or 'الاسم' in cn:
            col_map[c] = 'الاسم'
        if 'مؤهل' in cn or 'المؤهل' in cn:
            col_map[c] = 'المؤهل العلمي'
        if 'قسم' in cn or 'القسم' in cn:
            col_map[c] = 'القسم'
        if 'نوع' in cn or 'الوظيفة' in cn:
            col_map[c] = 'النوع'
        if 'يوم' in cn or 'دوام' in cn:
            col_map[c] = 'يوم الدوام'
    
    df.rename(columns=col_map, inplace=True)

    # إضافة عمود النوع إذا لم يكن موجوداً
    if 'النوع' not in df.columns:
        df['النوع'] = 'دكتور' if staff_type == 'doctors' else 'موظف'
    
    # إضافة عمود القسم للموظفين إذا لم يكن موجوداً
    if staff_type == 'employees' and 'القسم' not in df.columns:
        df['القسم'] = 'عام'

    # تحديد الأعمدة المطلوبة
    if staff_type == 'doctors':
        use_cols = [c for c in ['الاسم', 'المؤهل العلمي', 'النوع', 'يوم الدوام'] if c in df.columns]
    else:
        use_cols = [c for c in ['الاسم', 'القسم', 'النوع'] if c in df.columns]
    
    df = df[use_cols].copy()

    # ملء القيم الفارغة
    if 'الاسم' in df.columns:
        df['الاسم'] = df['الاسم'].ffill()
    if 'المؤهل العلمي' in df.columns:
        df['المؤهل العلمي'] = df['المؤهل العلمي'].ffill()
    if 'القسم' in df.columns:
        df['القسم'] = df['القسم'].fillna('عام')
    if 'النوع' in df.columns:
        df['النوع'] = df['النوع'].ffill()

    # إزالة الصفوف الفارغة
    if 'الاسم' in df.columns:
        df = df[~df['الاسم'].astype(str).str.contains('قسم|الاسم|^$', na=False, regex=True)]
        df = df[df['الاسم'].notna()]
        df = df[df['الاسم'].astype(str).str.strip() != '']
    
    df = df.drop_duplicates(subset=['الاسم'], keep='first').reset_index(drop=True)
    
    return df


def assign_roles_to_rooms(doctors_df, employees_df, room_configs, selected_date, allow_reuse=False, max_per_day=2):
    """توزيع الأدوار على القاعات النشطة.
    
    Args:
        doctors_df: DataFrame الدكاترة
        employees_df: DataFrame الموظفين (مع حقل القسم)
        room_configs: قائمة تكوينات القاعات [{"room": {...}, "monitors_count": n}]
        selected_date: التاريخ المحدد
        allow_reuse: السماح بإعادة استخدام الأشخاص عبر القاعات
        max_per_day: الحد الأقصى لتكرار الشخص في اليوم (افتراضي: 2)
    
    Returns:
        list: قائمة التوزيعات لكل قاعة
    
    ملاحظة: جميع الموظفين متاحون (الجمعة - الثلاثاء)
    القواعد:
    - 1-2 موظف فقط من كل قسم في كل قاعة
    - لا يتكرر الشخص أكثر من مرتين في اليوم
    """
    # فلترة الدكاترة حسب يوم الدوام (فقط الدكاترة)
    available_doctors = doctors_df[
        doctors_df.apply(lambda row: is_doctor_available_on_day(row, selected_date), axis=1)
    ].copy()
    
    # جميع الموظفين متاحون (الجمعة إلى الثلاثاء - بدون فلترة)
    available_employees = employees_df.copy()
    
    # تتبع المستخدمين المعينين واستخدامهم
    assigned_names = set()
    usage_count = defaultdict(int)  # عدد مرات استخدام كل شخص
    department_usage = defaultdict(lambda: defaultdict(int))  # استخدام الأقسام في كل قاعة
    
    # ترتيب الدكاترة حسب المؤهل
    priority = ["دكتوراه", "بورد", "ماجستير"]
    def rank_qual(q):
        try:
            q = str(q)
            for i, p in enumerate(priority):
                if p in q:
                    return i
            return len(priority)
        except Exception:
            return len(priority)
    
    if not available_doctors.empty and 'المؤهل العلمي' in available_doctors.columns:
        available_doctors['__rank__'] = available_doctors['المؤهل العلمي'].apply(rank_qual)
        available_doctors = available_doctors.sort_values('__rank__').drop(columns='__rank__').reset_index(drop=True)
        # خلط عشوائي للدكاترة ضمن كل فئة مؤهل
        available_doctors = available_doctors.sample(frac=1).reset_index(drop=True)
    
    # خلط الموظفين للتوزيع العشوائي (بدون random_state لنتائج مختلفة في كل مرة)
    if not available_employees.empty:
        available_employees = available_employees.sample(frac=1).reset_index(drop=True)
    
    results = []
    
    for config in room_configs:
        room = config["room"]
        monitors_count = config["monitors_count"]
        
        room_assignment = {
            "room_id": room["id"],
            "room_name": room["name"],
            "date": selected_date.strftime("%Y-%m-%d"),
            "chief": None,
            "secretary": None,
            "monitors": []
        }
        
        # 1. تعيين رئيس القاعة (دكتور فقط)
        for idx, row in available_doctors.iterrows():
            name = row.get('الاسم', '')
            if not allow_reuse and name in assigned_names:
                continue
            if usage_count[name] >= 2:  # لا يتكرر أكثر من مرتين
                continue
            
            room_assignment["chief"] = {
                "name": name,
                "qualification": row.get('المؤهل العلمي', ''),
                "type": "دكتور",
                "department": ""
            }
            assigned_names.add(name)
            usage_count[name] += 1
            available_doctors = available_doctors.drop(idx).reset_index(drop=True)
            break
        
        # 2. تعيين أمين السر (موظف) مع مراعاة القسم
        for idx, row in available_employees.iterrows():
            name = row.get('الاسم', '')
            department = row.get('القسم', 'عام')
            
            if not allow_reuse and name in assigned_names:
                continue
            if usage_count[name] >= 2:
                continue
            # تحقق من عدد الموظفين من هذا القسم في هذه القاعة
            if department_usage[room["id"]][department] >= 2:
                continue
            
            room_assignment["secretary"] = {
                "name": name,
                "qualification": "",
                "type": "موظف",
                "department": department
            }
            assigned_names.add(name)
            usage_count[name] += 1
            department_usage[room["id"]][department] += 1
            available_employees = available_employees.drop(idx).reset_index(drop=True)
            break
        
        # 3. تعيين المراقبين (موظفين) مع مراعاة القسم
        for _ in range(monitors_count):
            assigned = False
            for idx, row in available_employees.iterrows():
                name = row.get('الاسم', '')
                department = row.get('القسم', 'عام')
                
                if not allow_reuse and name in assigned_names:
                    continue
                if usage_count[name] >= 2:
                    continue
                # تحقق من عدد الموظفين من هذا القسم
                if department_usage[room["id"]][department] >= 2:
                    continue
                
                room_assignment["monitors"].append({
                    "name": name,
                    "qualification": "",
                    "type": "موظف",
                    "department": department
                })
                assigned_names.add(name)
                usage_count[name] += 1
                department_usage[room["id"]][department] += 1
                available_employees = available_employees.drop(idx).reset_index(drop=True)
                assigned = True
                break
            
            if not assigned:
                # إذا لم يتوفر موظفين، أضف خانة فارغة
                room_assignment["monitors"].append({
                    "name": "",
                    "qualification": "",
                    "type": "",
                    "department": ""
                })
        
        results.append(room_assignment)
    
    return results


def generate_daily_schedule(doctors_df, employees_df, room_configs, selected_date, allow_reuse=False, period_info=None):
    """إنشاء جدول يومي كامل للقاعات.
    
    Args:
        period_info: معلومات الفترة {"name": "الفترة الأولى", "time": "10:00 - 11:00"}
    
    Returns:
        DataFrame: جدول منظم للتصدير
    """
    assignments = assign_roles_to_rooms(
        doctors_df, employees_df, room_configs, selected_date, allow_reuse
    )
    
    rows = []
    for assignment in assignments:
        date_str = assignment["date"]
        room_name = assignment["room_name"]
        
        # معلومات الفترة
        period_name = period_info.get("name", "") if period_info else ""
        period_time = period_info.get("time", "") if period_info else ""
        
        # رئيس القاعة
        if assignment["chief"]:
            rows.append({
                "التاريخ": date_str,
                "الفترة": period_name,
                "الوقت": period_time,
                "القاعة": room_name,
                "الاسم": assignment["chief"]["name"],
                "المؤهل العلمي": assignment["chief"]["qualification"],
                "النوع": assignment["chief"]["type"],
                "القسم": assignment["chief"].get("department", ""),
                "المنصب": "رئيس قاعة"
            })
        
        # أمين السر
        if assignment["secretary"]:
            rows.append({
                "التاريخ": date_str,
                "الفترة": period_name,
                "الوقت": period_time,
                "القاعة": room_name,
                "الاسم": assignment["secretary"]["name"],
                "المؤهل العلمي": assignment["secretary"]["qualification"],
                "النوع": assignment["secretary"]["type"],
                "القسم": assignment["secretary"].get("department", ""),
                "المنصب": "أمين سر"
            })
        
        # المراقبون
        for monitor in assignment["monitors"]:
            if monitor["name"]:  # فقط إضافة المراقبين الذين لديهم أسماء
                rows.append({
                    "التاريخ": date_str,
                    "الفترة": period_name,
                    "الوقت": period_time,
                    "القاعة": room_name,
                    "الاسم": monitor["name"],
                    "المؤهل العلمي": monitor["qualification"],
                    "النوع": monitor["type"],
                    "القسم": monitor.get("department", ""),
                    "المنصب": "مراقب"
                })
    
    return pd.DataFrame(rows)
