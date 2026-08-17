from aiogram import Dispatcher, types, Router, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, CallbackQuery
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime, timedelta 
import os
from dotenv import load_dotenv
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from inline_keyboard import main_menu, build_inline_keyboard, parsing, TimePagination, TimeSelect, choose_menu
from sheets import append_row, get_admin_worksheet, del_, get_all_records
load_dotenv()
router = Router()



class BookingState(StatesGroup):
    NAME = State()
    PHONE = State()
    DATE_OF_WEEK = State()


@router.message(Command("start"))
async def start_message(message: Message):
    await message.answer("Здраствуйте! Я бот для бронирования записи.", reply_markup=main_menu())
    if message.from_user.id == int(os.getenv("ADMIN_ID")):
        await message.answer("Вы являетесь администратором. Чтобы просмотреть все записи, используйте команду /view_all.")
        
@router.message(Command("view_all"))
async def view_all_records(message: Message):
    if message.from_user.id == int(os.getenv("ADMIN_ID")):
        records = get_all_records()
        if records:
            for record in records:
                await message.answer(f'Запись: Имя:{record["Имя"]}, Телефон: {record["Номер Телефона"]}, Пользователь: {record["Username"]},Телеграм ID: {record["Telegram ID"]}, Дата: {record["День недели"]}, Время: {record["Время"]}')
        else:
            await message.answer("Нет записей.") 
@router.message(F.text == "Забронировать")
async def book(message: Message, state: FSMContext):
    await state.set_state(BookingState.NAME)
    await message.answer("Пожалуйста, введите ваше имя:")

@router.message(BookingState.NAME)
async def process_name(message: Message, state: FSMContext):
    if not message.text.strip():
        await message.answer("Пожалуйста, введите корректное имя.")
        return
    await state.update_data(name=message.text)
    await state.set_state(BookingState.PHONE)
    await message.answer("Пожалуйста, введите ваш номер телефона:")
    

@router.message(BookingState.PHONE)
async def process_phone(message: Message, state: FSMContext):
    if not message.text.isdigit() or len(message.text) < 10:
        await message.answer("Пожалуйста, введите корректный номер телефона (только цифры, минимум 10 цифр и без +).")
        return
    await state.update_data(phone=message.text)
    await state.set_state(BookingState.DATE_OF_WEEK)
    await message.answer(
        "Пожалуйста, выберите доступное время:",
        reply_markup=build_inline_keyboard(parsing(), page=0)
    )
@router.callback_query(TimePagination.filter())
async def process_page_change(callback: CallbackQuery, callback_data: TimePagination):
    new_page = callback_data.page
    new_keyboard = build_inline_keyboard(page=new_page, day_filter=callback_data.day)
    await callback.message.edit_reply_markup(reply_markup=new_keyboard)
    await callback.answer()

@router.callback_query(TimeSelect.filter())
async def process_time_select(callback: CallbackQuery, callback_data: TimeSelect, state: FSMContext):
    original_time = callback_data.time.replace('-',':')
    data = await state.get_data()
    name = data.get('name')
    phone = data.get('phone')
    await state.update_data(day=callback_data.day, time=original_time)
    text = (
        "Пожалуйста, убедитесь в правильности введенных данных. "
        "Если все верно, нажмите \"Подтвердить\".\n\n"
        f"Имя: {name}\n"
        f"Телефон: {phone}\n"
        f"Дата бронирования: {callback_data.day} в {original_time}"
    )
    
    await callback.message.answer(text=text, reply_markup=choose_menu())
    
@router.callback_query(F.data == "delete")
async def delete_callback(callback: CallbackQuery):
    await callback.message.delete()
    await callback.answer()  
    
@router.callback_query(F.data == "confirm")
async def confirm_booking(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    username = callback.from_user.username
    del_(day=data.get('day'), time_val=data.get('time'))
    if not username:
        username = 'Отсутстует'
    append_row([data.get('name'), data.get('phone'), callback.from_user.id, username, data.get('time'), data.get('day')])

    await callback.message.answer("Ваша запись успешно подтверждена!")
    await callback.message.answer(f'Обнаружена новая запись!\nИмя: {data.get("name")}\nТелефон: {data.get("phone")}\nПользователь: {username}\nДата: {data.get("day")}\nВремя: {data.get("time")}', message_thread_id=int(os.getenv("ADMIN_ID")))
    await state.clear()  # Очищаем состояние после завершения процесса бронирования


@router.callback_query(F.data == "cancel")
async def cancel_booking(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.answer("Ваша запись отменена!")
    
