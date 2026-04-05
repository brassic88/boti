import asyncio
from aiogram import Bot, Dispatcher, Router, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime, timedelta
import config, db, kb

bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher(); router = Router(); scheduler = AsyncIOScheduler()
database = db.db

class Form(StatesGroup):
    add_l_day = State(); add_l_sub = State()
    add_t_cat = State(); add_t_title = State(); add_t_date = State(); add_t_time = State()

async def remind(uid, title):
    try: await bot.send_message(uid, f"🔔 <b>НАПОМИНАНИЕ!</b>\nЧерез час дедлайн: {title}", parse_mode="HTML")
    except: pass

@router.message(Command("start"))
async def start(m, state: FSMContext):
    await state.clear()
    await m.answer("🎓 Учебный помощник запущен!", reply_markup=kb.main_menu())

@router.callback_query(F.data == "to_main")
async def to_main(c, state: FSMContext):
    await state.clear()
    await c.message.edit_text("Главное меню:", reply_markup=kb.main_menu())

# --- РАСПИСАНИЕ ---
@router.callback_query(F.data == "add_lesson")
async def add_l(c, state: FSMContext):
    await c.message.edit_text("Выбери день:", reply_markup=kb.days_kb("al"))
    await state.set_state(Form.add_l_day)

@router.callback_query(F.data.startswith("al_"), Form.add_l_day)
async def al_day(c, state: FSMContext):
    await state.update_data(day=c.data.split("_")[1])
    await c.message.edit_text("Что за предмет?", reply_markup=kb.subjects_kb())
    await state.set_state(Form.add_l_sub)

@router.callback_query(F.data.startswith("sub_"), Form.add_l_sub)
async def al_sub(c, state: FSMContext):
    sub = c.data.split("_")[1]
    if sub == "custom":
        await c.message.answer("Введи название вручную:")
        return
    data = await state.get_data()
    database.add_lesson(c.from_user.id, data['day'], sub)
    await c.message.answer(f"✅ Добавлено: {sub} ({data['day']})", reply_markup=kb.main_menu())
    await state.clear()

@router.message(Form.add_l_sub)
async def al_sub_text(m, state: FSMContext):
    data = await state.get_data()
    database.add_lesson(m.from_user.id, data['day'], m.text)
    await m.answer(f"✅ Добавлено: {m.text}", reply_markup=kb.main_menu()); await state.clear()

@router.callback_query(F.data == "view_sched")
async def vs(c): await c.message.edit_text("Выбери день:", reply_markup=kb.days_kb("vs"))

@router.callback_query(F.data.startswith("vs_"))
async def vs_day(c):
    day = c.data.split("_")[1]
    res = database.get_schedule(c.from_user.id, day)
    text = f"📅 <b>{day}:</b>\n\n" + ("Пар нет!" if not res else "\n".join([f"{i+1}. {l[0]}" for i, l in enumerate(res)]))
    await c.message.edit_text(text, parse_mode="HTML", reply_markup=kb.main_menu())

# --- ДЕДЛАЙНЫ ---
@router.callback_query(F.data == "view_tasks")
async def vt(c):
    database.cursor.execute("SELECT id, category, title, date, time FROM tasks WHERE user_id = ? ORDER BY date", (c.from_user.id,))
    tasks = database.cursor.fetchall()
    if not tasks: return await c.message.edit_text("Задач нет!", reply_markup=kb.main_menu())
    await c.message.edit_text("⏳ Твои задачи:")
    for t in tasks:
        await c.message.answer(f"📍 [{t[1]}] {t[2]}\n🗓 {t[3]} в {t[4]}", reply_markup=kb.delete_task_kb(t[0]))

@router.callback_query(F.data.startswith("del_"))
async def dt(c):
    database.delete_task(c.data.split("_")[1], c.from_user.id)
    await c.message.delete(); await c.answer("Удалено")

@router.callback_query(F.data == "add_task")
async def at(c, state: FSMContext):
    await c.message.edit_text("Категория:", reply_markup=kb.categories_kb()); await state.set_state(Form.add_t_cat)

@router.callback_query(F.data.startswith("cat_"), Form.add_t_cat)
async def at_cat(c, state: FSMContext):
    cat = c.data.split("_")[1]
    if cat == "custom": return await c.message.answer("Введи свою категорию:")
    await state.update_data(cat=cat); await c.message.answer("Название задачи:"); await state.set_state(Form.add_t_title)

@router.message(Form.add_t_title)
async def at_title(m, state: FSMContext):
    await state.update_data(title=m.text); await m.answer("Выбери дату:", reply_markup=kb.calendar_kb("atd"))
    await state.set_state(Form.add_t_date)

@router.callback_query(F.data.startswith("atd_"), Form.add_t_date)
async def at_date(c, state: FSMContext):
    await state.update_data(date=c.data.split("_")[1]); await c.message.edit_text("Время:", reply_markup=kb.time_kb())
    await state.set_state(Form.add_t_time)

@router.callback_query(F.data.startswith("time_"), Form.add_t_time)
async def at_time(c, state: FSMContext):
    t = c.data.split("_")[1]
    if t == "custom": return await c.message.answer("Введи время (ЧЧ:ММ):")
    await finish(c.message, state, t, c.from_user.id)

@router.message(Form.add_t_time)
async def at_time_text(m, state: FSMContext): await finish(m, state, m.text, m.from_user.id)

async def finish(mo, state, t, uid):
    data = await state.get_data()
    # Очищаем время от лишних пробелов, если вводили вручную
    t = t.strip()
    
    # Исправляем формат, если пользователь ввел 9:00 вместо 09:00
    if len(t) == 4 and ":" in t:
        t = "0" + t

    try:
        # Пытаемся превратить дату и время в объект Python
        dt_val = datetime.strptime(f"{data['date']} {t}", "%Y-%m-%d %H:%M")
        
        # Проверка на прошлое время
        if dt_val < datetime.now():
            text = "❌ Это время уже прошло! Выберите будущее."
            if isinstance(mo, types.Message):
                return await mo.answer(text)
            else:
                return await mo.edit_text(text, reply_markup=kb.main_menu())

        # Если всё ок — пишем в базу
        database.add_task(uid, data['cat'], data['title'], data['date'], t)
        
        # Ставим напоминание за 1 час (если до него еще есть время)
        run_dt = dt_val - timedelta(hours=1)
        if run_dt > datetime.now():
            scheduler.add_job(remind, 'date', run_date=run_dt, args=[uid, data['title']])
        
        res = f"✅ Сохранено: {data['title']}\n📅 {data['date']} в {t}"
        if isinstance(mo, types.Message):
            await mo.answer(res, reply_markup=kb.main_menu())
        else:
            await mo.edit_text(res, reply_markup=kb.main_menu())
        
        await state.clear()

    except ValueError:
        # Если пришло что-то совсем не похожее на время
        text = "❌ Ошибка формата! Введите время как ЧЧ:ММ (например, 09:00 или 15:30)."
        if isinstance(mo, types.Message):
            await mo.answer(text)
        else:
            await mo.edit_text(text, reply_markup=kb.main_menu())

async def main():
    dp.include_router(router); scheduler.start()
    await dp.start_polling(bot)

if __name__ == "__main__": asyncio.run(main())