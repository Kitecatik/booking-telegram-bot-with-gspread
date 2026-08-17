from aiogram.types import Message, KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sheets import get_all_admin_records
from aiogram.filters.callback_data import CallbackData
import math

class TimePagination(CallbackData, prefix="times_page"):
    day: str
    page: int

class TimeSelect(CallbackData, prefix="time"):
    day: str
    time: str

order = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресение']


PAGE_SIZE = 6 


def parsing() -> list[tuple[str, str]]:

    schedule = []

    # Проходим по каждому словарю в списке
    for record in get_all_admin_records():
        # Проходим по каждой паре день-время в словаре
        for day, time in record.items():
            # Если время не указано (пустая строка или None), пропускаем
            if not time:
                continue
            
            clean_day = str(day).strip()
            clean_time = str(time).strip()
            
            schedule.append((clean_day, clean_time))

    schedule.sort(key=lambda item: order.index(item[0]) if item[0] in order else 99)

    return schedule
            

def build_inline_keyboard(schedule: list = None, page: int = 0, day_filter: str = "all") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    
    if schedule is None:
        schedule = parsing()

    total_items = len(schedule)
    total_pages = math.ceil(total_items / PAGE_SIZE) if total_items > 0 else 1
    
    page = max(0, min(page, total_pages - 1))

    start_idx = page * PAGE_SIZE
    end_idx = start_idx + PAGE_SIZE
    current_page_items = schedule[start_idx:end_idx]

    # Добавление кнопок слотов
    for day, time in current_page_items:
        # ЗАМЕНА: убираем двоеточие из callback_data, чтобы Aiogram не выдавал ошибку
        safe_time = str(time).replace(":", "-")
        
        builder.button(
            text=f"{day} - {time}",  # На самой кнопке пользователю виден привычный формат (11:00)
            callback_data=TimeSelect(day=day, time=safe_time).pack()
        )

    # Настройка сетки кнопок
    rows_structure = [2] * (len(current_page_items) // 2)
    if len(current_page_items) % 2 != 0:
        rows_structure.append(1)

    # Навигация
    if total_pages > 1:
        nav_buttons = []
        
        if page > 0:
            nav_buttons.append(
                InlineKeyboardButton(
                    text="⬅️", 
                    callback_data=TimePagination(day=day_filter, page=page - 1).pack()
                )
            )
        else:
            nav_buttons.append(InlineKeyboardButton(text="⛔", callback_data="ignore"))

        nav_buttons.append(
            InlineKeyboardButton(
                text=f"{page + 1}/{total_pages}", 
                callback_data="ignore"
            )
        )

        if page < total_pages - 1:
            nav_buttons.append(
                InlineKeyboardButton(
                    text="➡️", 
                    callback_data=TimePagination(day=day_filter, page=page + 1).pack()
                )
            )
        else:
            nav_buttons.append(InlineKeyboardButton(text="⛔", callback_data="delete"))

        builder.row(*nav_buttons)

    builder.adjust(*rows_structure, 3 if total_pages > 1 else 2)

    return builder.as_markup()

def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Забронировать")]],
        resize_keyboard=True,   
        one_time_keyboard=False 
    )

def choose_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Подтвердить", callback_data="confirm"),
                InlineKeyboardButton(text="Отменить", callback_data="cancel"),
            ]
        ]
    )

    