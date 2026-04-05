import calendar
from datetime import datetime
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📅 Расписание", callback_data="view_sched"), InlineKeyboardButton(text="📝 Добавить пару", callback_data="add_lesson")],
        [InlineKeyboardButton(text="➕ Новый дедлайн", callback_data="add_task"), InlineKeyboardButton(text="⏳ Все задачи", callback_data="view_tasks")]
    ])

def days_kb(prefix):
    days = [("Пн", "Пн"), ("Вт", "Вт"), ("Ср", "Ср"), ("Чт", "Чт"), ("Пт", "Пт"), ("Сб", "Сб"), ("Вс", "Вс")]
    btns = []
    row = [InlineKeyboardButton(text=d[0], callback_data=f"{prefix}_{d[1]}") for d in days[:4]]
    btns.append(row)
    row = [InlineKeyboardButton(text=d[0], callback_data=f"{prefix}_{d[1]}") for d in days[4:]]
    btns.append(row)
    btns.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="to_main")])
    return InlineKeyboardMarkup(inline_keyboard=btns)

def subjects_kb():
    subs = ["Математика", "Русский яз.", "Литература", "Общество", "Физика", "Химия", "История", "Английский"]
    btns = [[InlineKeyboardButton(text=subs[i], callback_data=f"sub_{subs[i]}"),
             InlineKeyboardButton(text=subs[i+1], callback_data=f"sub_{subs[i+1]}")] for i in range(0, len(subs), 2)]
    btns.append([InlineKeyboardButton(text="⌨️ Свой вариант", callback_data="sub_custom")])
    return InlineKeyboardMarkup(inline_keyboard=btns)

def categories_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎓 Учёба", callback_data="cat_Учёба"), InlineKeyboardButton(text="💼 Работа", callback_data="cat_Работа")],
        [InlineKeyboardButton(text="🌈 Другое", callback_data="cat_custom"), InlineKeyboardButton(text="⬅️ Назад", callback_data="to_main")]
    ])

def time_kb():
    times = ["08:30", "10:00", "12:00", "14:00", "16:00", "18:00"]
    btns = [[InlineKeyboardButton(text=times[i], callback_data=f"time_{times[i]}"),
             InlineKeyboardButton(text=times[i+1], callback_data=f"time_{times[i+1]}")] for i in range(0, len(times), 2)]
    btns.append([InlineKeyboardButton(text="⌨️ Своё время", callback_data="time_custom")])
    return InlineKeyboardMarkup(inline_keyboard=btns)

def delete_task_kb(t_id):
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="❌ Удалить", callback_data=f"del_{t_id}")]])

def calendar_kb(prefix):
    now = datetime.now()
    month, year = now.month, now.year
    kb = [[InlineKeyboardButton(text=f"{calendar.month_name[month]} {year}", callback_data="ignore")]]
    for week in calendar.monthcalendar(year, month):
        row = [InlineKeyboardButton(text=str(d) if d != 0 else " ", callback_data=f"{prefix}_{year}-{month:02d}-{d:02d}" if d != 0 else "ignore") for d in week]
        kb.append(row)
    return InlineKeyboardMarkup(inline_keyboard=kb)