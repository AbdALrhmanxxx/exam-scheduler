"""Export helpers: save DataFrame to Excel with beautiful formatting."""
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter


def _format_worksheet(ws, df: pd.DataFrame):
    """تنسيق أنيق جداً لورقة العمل."""
    # ألوان احترافية
    header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")  # أزرق داكن
    header_font = Font(name='Arial', bold=True, size=12, color="FFFFFF")  # أبيض
    
    # تنسيق الصفوف
    even_row_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")  # رمادي فاتح
    odd_row_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")  # أبيض
    
    # خطوط الجداول
    thin_border = Border(
        left=Side(style='thin', color='CBD5E1'),
        right=Side(style='thin', color='CBD5E1'),
        top=Side(style='thin', color='CBD5E1'),
        bottom=Side(style='thin', color='CBD5E1')
    )
    
    # تنسيق رأس الجدول
    for col_idx, col in enumerate(df.columns, 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = thin_border
        
        # تعيين عرض الأعمدة
        col_letter = get_column_letter(col_idx)
        if 'الاسم' in col:
            ws.column_dimensions[col_letter].width = 25
        elif 'القاعة' in col:
            ws.column_dimensions[col_letter].width = 15
        elif 'المنصب' in col:
            ws.column_dimensions[col_letter].width = 18
        elif 'القسم' in col:
            ws.column_dimensions[col_letter].width = 20
        else:
            ws.column_dimensions[col_letter].width = 20
    
    # تنسيق صفوف البيانات
    data_font = Font(name='Arial', size=11)
    for row_idx in range(2, ws.max_row + 1):
        # تلوين صفوف متناوب
        fill = even_row_fill if row_idx % 2 == 0 else odd_row_fill
        
        for col_idx in range(1, len(df.columns) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.font = data_font
            cell.fill = fill
            cell.alignment = Alignment(horizontal="right", vertical="center")
            cell.border = thin_border
            
            # تنسيق خاص للمنصب
            if df.columns[col_idx-1] == 'المنصب':
                value = str(cell.value)
                if 'رئيس' in value:
                    cell.font = Font(name='Arial', size=11, bold=True, color="1E3A8A")
                elif 'أمين' in value:
                    cell.font = Font(name='Arial', size=11, color="059669")
                elif 'مراقب' in value:
                    cell.font = Font(name='Arial', size=11, color="7C3AED")
        
        ws.row_dimensions[row_idx].height = 28
    
    # ارتفاع صف الرأس
    ws.row_dimensions[1].height = 35
    
    # اتجاه من اليمين لليسار
    ws.sheet_view.rightToLeft = True
    
    # تجميد الصف الأول
    ws.freeze_panes = 'A2'


def _pivot_roles(df: pd.DataFrame) -> pd.DataFrame:
    """Pivot assignments so each row represents one قاعة with separate columns for roles."""
    if df is None or df.empty:
        return pd.DataFrame(columns=['الفترة', 'الوقت', 'القاعة', 'رئيس القاعة', 'أمين السر', 'مراقب 1', 'مراقب 2', 'مراقب 3', 'مراقب 4'])

    df = df.copy()
    keys = [col for col in ['الفترة', 'الوقت', 'القاعة'] if col in df.columns]
    if not keys:
        keys = ['التاريخ'] if 'التاريخ' in df.columns else []

    rows = []
    for key_vals, grp in df.groupby(keys, sort=False):
        if not isinstance(key_vals, tuple):
            key_vals = (key_vals,)
        row = {k: v for k, v in zip(keys, key_vals)}
        row.update({'رئيس القاعة': '', 'أمين السر': '', 'مراقب 1': '', 'مراقب 2': '', 'مراقب 3': '', 'مراقب 4': ''})
        
        monitors = []
        for _, r in grp.iterrows():
            role = r.get('المنصب', '')
            name = r.get('الاسم', '')
            
            # عرض الاسم فقط بدون القسم
            display_name = name
            
            if role == 'رئيس قاعة' and not row['رئيس القاعة']:
                row['رئيس القاعة'] = display_name
            elif role == 'أمين سر' and not row['أمين السر']:
                row['أمين السر'] = display_name
            elif role == 'مراقب':
                monitors.append(display_name)
        
        for i in range(4):
            row[f'مراقب {i+1}'] = monitors[i] if i < len(monitors) else ''
        rows.append(row)

    col_order = keys + ['رئيس القاعة', 'أمين السر', 'مراقب 1', 'مراقب 2', 'مراقب 3', 'مراقب 4']
    out_df = pd.DataFrame(rows)
    return out_df[[c for c in col_order if c in out_df.columns]]


def save_output_df(output_df: pd.DataFrame, file_path: str, export_sheets: bool = True, export_pdf_flag: bool = False, pdf_func=None):
    """Save output_df to Excel with beautiful formatting."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill, Border, Side

    def _format_worksheet_with_offset(ws, df: pd.DataFrame, header_row: int):
        """تنسيق أنيق مع إزاحة الرأس."""
        # ألوان احترافية
        header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
        header_font = Font(name='Arial', bold=True, size=12, color="FFFFFF")
        
        # تنسيق الصفوف
        even_row_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
        odd_row_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
        
        # خطوط الجداول
        thin_border = Border(
            left=Side(style='thin', color='CBD5E1'),
            right=Side(style='thin', color='CBD5E1'),
            top=Side(style='thin', color='CBD5E1'),
            bottom=Side(style='thin', color='CBD5E1')
        )
        
        # تنسيق رأس الجدول
        for col_idx, col in enumerate(df.columns, 1):
            cell = ws.cell(row=header_row, column=col_idx)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = thin_border
            
            # تعيين عرض الأعمدة
            col_letter = get_column_letter(col_idx)
            if 'الاسم' in col or 'رئيس' in col or 'أمين' in col or 'مراقب' in col:
                ws.column_dimensions[col_letter].width = 28
            elif 'القاعة' in col:
                ws.column_dimensions[col_letter].width = 15
            elif 'التاريخ' in col:
                ws.column_dimensions[col_letter].width = 15
            else:
                ws.column_dimensions[col_letter].width = 20
        
        # تنسيق صفوف البيانات
        data_font = Font(name='Arial', size=11)
        for row_idx in range(header_row + 1, ws.max_row + 1):
            fill = even_row_fill if (row_idx - header_row) % 2 == 0 else odd_row_fill
            
            for col_idx in range(1, len(df.columns) + 1):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.font = data_font
                cell.fill = fill
                cell.alignment = Alignment(horizontal="right", vertical="center", wrap_text=True)
                cell.border = thin_border
                
                # خانة لم يتوفر لها أحد
                if str(cell.value).startswith('⚠'):
                    cell.font = Font(name='Arial', size=11, bold=True, color="B91C1C")
                    cell.fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
            
            ws.row_dimensions[row_idx].height = 30
        
        ws.row_dimensions[header_row].height = 40
        ws.sheet_view.rightToLeft = True
        ws.freeze_panes = f'A{header_row + 1}'
    # نسخ البيانات
    output_df = output_df.copy()

    # نسخ البيانات
    output_df = output_df.copy()

    # Pivot roles so each قاعة row holds role columns
    display_df = _pivot_roles(output_df)

    with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
        if export_sheets and 'التاريخ' in display_df.columns:
            for date_val, df_date in display_df.groupby('التاريخ', sort=False):
                sheet_name = str(date_val)[:31]
                df_sheet = df_date.copy()
                
                # كتابة البيانات مع ترك صفين للعنوان
                df_sheet.to_excel(writer, index=False, sheet_name=sheet_name, startrow=2)
                ws = writer.sheets[sheet_name]
                
                # العنوان الرئيسي - صف 1
                title_text = f"جدول توزيع المراقبة الامتحانية"
                title_cell = ws.cell(row=1, column=1, value=title_text)
                title_cell.font = Font(name='Arial', bold=True, size=16, color="1E3A8A")
                title_cell.alignment = Alignment(horizontal="center", vertical="center")
                ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(1, df_sheet.shape[1]))
                ws.row_dimensions[1].height = 35
                
                # التاريخ - صف 2
                date_text = f"التاريخ: {date_val}"
                date_cell = ws.cell(row=2, column=1, value=date_text)
                date_cell.font = Font(name='Arial', bold=True, size=12, color="059669")
                date_cell.alignment = Alignment(horizontal="center", vertical="center")
                ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max(1, df_sheet.shape[1]))
                ws.row_dimensions[2].height = 25
                
                # تنسيق الجدول
                _format_worksheet_with_offset(ws, df_sheet, header_row=3)
        else:
            sheet_name = "جدول المراقبة"
            display_df.to_excel(writer, index=False, sheet_name=sheet_name, startrow=2)
            ws = writer.sheets[sheet_name]
            
            # العنوان
            date_val = output_df['التاريخ'].iloc[0] if 'التاريخ' in output_df.columns and not output_df.empty else ''
            title_text = f"جدول توزيع المراقبة الامتحانية"
            title_cell = ws.cell(row=1, column=1, value=title_text)
            title_cell.font = Font(name='Arial', bold=True, size=16, color="1E3A8A")
            title_cell.alignment = Alignment(horizontal="center", vertical="center")
            ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(1, display_df.shape[1]))
            ws.row_dimensions[1].height = 35
            
            # التاريخ
            if date_val:
                date_text = f"التاريخ: {date_val}"
                date_cell = ws.cell(row=2, column=1, value=date_text)
                date_cell.font = Font(name='Arial', bold=True, size=12, color="059669")
                date_cell.alignment = Alignment(horizontal="center", vertical="center")
                ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max(1, display_df.shape[1]))
                ws.row_dimensions[2].height = 25
            
            _format_worksheet_with_offset(ws, display_df, header_row=3)