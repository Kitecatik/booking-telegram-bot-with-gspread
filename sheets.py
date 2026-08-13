import gspread
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv
import os

load_dotenv()
spreadsheet_id = os.getenv("SPREADSHEET_ID")
credentials_path = os.getenv("CREDENTIALS_PATH")
admin_sheet_id = os.getenv("ADMINSHEET_ID")
scope = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]
DAY_TO_COL = {
    'Понедельник': 1, 'Вторник': 2, 'Среда': 3, 
    'Четверг': 4, 'Пятница': 5, 'Суббота': 6, 'Воскресенье': 7
}
credentials = Credentials.from_service_account_file(credentials_path, scopes=scope)
gc = gspread.authorize(credentials)
spreadsheet = gc.open_by_key(spreadsheet_id)
admin_sheet = gc.open_by_key(admin_sheet_id)

def get_worksheet():
    worksheet = spreadsheet.sheet1
    return worksheet
def get_admin_worksheet():
    worksheet = admin_sheet.sheet1
    return worksheet

def append_row(data: list):
    worksheet = get_worksheet()
    worksheet.append_row(data)

def get_all_records():
    worksheet = get_worksheet()
    records = worksheet.get_all_records()
    return records
    
def get_all_admin_records():
    worksheet = get_admin_worksheet()
    records = worksheet.get_all_records()
    return records

def del_(day: str, time_val: str):

    col_index = DAY_TO_COL.get(day)
    if not col_index:
        return False, "День недели не найден."

    worksheet = get_admin_worksheet()
    
    # Получаем все значения конкретной колонки
    column_values = worksheet.col_values(col_index)
    
    # Ищем строку, где значение совпадает с выбранным временем
    for row_idx, val in enumerate(column_values, start=1):
        if val == time_val:
            # Очищаем найденную ячейку
            worksheet.update_cell(row_idx, col_index, '')
            return True, f"Успешно удалено: {day} — {time_val}"
            
    return False, "Указанное время не найдено в таблице."