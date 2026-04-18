import asyncio
import datetime
import os
import sqlite3

from aiogram import Bot, Dispatcher, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from dotenv import load_dotenv
from database import add_sleep_log, get_last_sleep_logs, init_db

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я Кондратий. \n"
        "Твой бот для трекинга сна, питания и тренировок.\n\n"
        f"{get_commands_text()}"
    )


def get_commands_text():
    return (
        "Доступные команды:\n"
        "/start - запуск бота\n"
        "/sleep <часы> - записать время сна\n"
        "/workout <упражнения> <минуты> - записать тренировку\n"
        "/stats - показать статистику\n"
        "/help - помощь"
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        f"{get_commands_text()}"
    )


def get_user_id(message: Message):
    if message.from_user is None:
        return None
    return message.from_user.id


@router.message(Command("sleep"))
async def cmd_sleep(message: Message):
    text = message.text or ""
    parts = text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Пожалуйста, укажите количество часов, например: /sleep 7")
        return

    try:
        hours = float(parts[1].replace(",", "."))
    except ValueError:
        await message.answer("Неправильный формат. Укажите число часов, например: /sleep 7.5")
        return

    if hours <= 0:
        await message.answer("Количество часов должно быть больше нуля.")
        return

    user_id = get_user_id(message)
    if user_id is None:
        await message.answer("Не удалось определить пользователя.")
        return

    created_at = datetime.datetime.utcnow().replace(microsecond=0).isoformat(sep=" ")
    add_sleep_log(user_id, hours, created_at)
    await message.answer(f"Записано: {hours} часов сна. Хорошего отдыха!")


@router.message(Command("workout"))
async def cmd_workout(message: Message):
    text = message.text or ""
    parts = text.split(maxsplit=1)
    if len(parts) < 3:
        await message.answer("Укажите упражнение и количество минут, например: /workout приседания 30")
        return

    workout_text, minutes_text = rest_parts
    try:
        minutes = int(minutes_text)
    except ValueError:
        await message.answer("Неправильный формат минут. Укажите целое число, например: /workout приседания 30")
        return

    if minutes <= 0:
        await message.answer("Количество минут должно быть больше нуля.")
        return

    user_id = get_user_id(message)
    if user_id is None:
        await message.answer("Не удалось определить пользователя.")
        return

    created_at = datetime.datetime.utcnow().replace(microsecond=0).isoformat(sep=" ")
    add_workout_log(user_id, workout_text, minutes, created_at)
    await message.answer(f"Записано: {workout_text} — {minutes} мин. Отличная работа!")


@router.message(Command("sleep_stats"))
async def cmd_sleep_stats(message: Message):
    text = message.text or ""
    parts = text.split(maxsplit=1)
    limit = 5

    if len(parts) > 1:
        try:
            limit = int(parts[1])
            if limit <= 0:
                raise ValueError()
        except ValueError:
            await message.answer("Укажите положительное целое число записей, например: /sleep_stats 5")
            return

    user_id = get_user_id(message)
    if user_id is None:
        await message.answer("Не удалось определить пользователя.")
        return

    rows = get_last_sleep_logs(user_id, limit)
    if not rows:
        await message.answer("Записей сна пока нет.")
        return

    lines = [f"Последние {len(rows)} записей:"]
    for created_at, sleep_hours in rows:
        lines.append(f"{created_at} — {sleep_hours} ч")

    await message.answer("\n".join(lines))

def add_workout_log(user_id: int, workout_text: str, minutes: int, created_at: str) -> int:
    conn = sqlite3.connect("bot.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO workout_logs (user_id, workout_text, minutes, created_at)
        VALUES (?, ?, ?, ?)
    """, (user_id, workout_text, minutes, created_at))

    conn.commit()
    workout_id = cursor.lastrowid
    conn.close()

    return workout_id

def get_last_workout_logs(user_id: int, limit: int = 5) -> list[tuple]:
    conn = sqlite3.connect("bot.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, workout_text, minutes, created_at
        FROM workout_logs
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT ?
    """, (user_id, limit))

    rows = cursor.fetchall()
    conn.close()

    return rows

async def main():
    
    if not BOT_TOKEN:
        raise ValueError("Не найден BOT_TOKEN в .env")

    init_db()  # Initialize the database

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())