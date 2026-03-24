from datetime import datetime, timedelta

from telegram import ReplyKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from database import add_user, get_users_count

TOKEN = "8707578530:AAEds4p6-Tyi5rRJ7Tzi6CHKaEYPzwh4MSY"

SCHEDULE = {
    "Monday": [
        "1) 08:30–09:50 — Вища математика",
        "2) 10:00–11:20 — Програмування",
        "3) 11:40–13:00 — Англійська мова",
    ],
    "Tuesday": [
        "1) 08:30–09:50 — Комп'ютерні мережі",
        "2) 10:00–11:20 — Бази даних",
        "3) 11:40–13:00 — Фізика",
    ],
    "Wednesday": [
        "1) 08:30–09:50 — Операційні системи",
        "2) 10:00–11:20 — Web-технології",
    ],
    "Thursday": [
        "1) 08:30–09:50 — Алгоритми та структури даних",
        "2) 10:00–11:20 — Програмна інженерія",
        "3) 11:40–13:00 — Фізичне виховання",
    ],
    "Friday": [
        "1) 08:30–09:50 — Теорія ймовірностей",
        "2) 10:00–11:20 — Мобільна розробка",
    ],
    "Saturday": [],
    "Sunday": [],
}

WEEK_DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

DAY_NAMES_UA = {
    "Monday": "Понеділок",
    "Tuesday": "Вівторок",
    "Wednesday": "Середа",
    "Thursday": "Четвер",
    "Friday": "П’ятниця",
    "Saturday": "Субота",
    "Sunday": "Неділя",
}

MAIN_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["Сьогодні", "Завтра"],
        ["На тиждень", "Увесь розклад"],
        ["Статистика", "Допомога"],
    ],
    resize_keyboard=True
)


def get_schedule_for_day(day_en: str) -> str:
    lessons = SCHEDULE.get(day_en, [])
    day_ua = DAY_NAMES_UA.get(day_en, day_en)

    if not lessons:
        return f"📅 {day_ua}\nНа цей день занять немає."

    return f"📅 {day_ua}\n" + "\n".join(lessons)


def get_today_day() -> str:
    return WEEK_DAYS[datetime.now().weekday()]


def get_tomorrow_day() -> str:
    tomorrow = datetime.now() + timedelta(days=1)
    return WEEK_DAYS[tomorrow.weekday()]


def get_full_week_schedule() -> str:
    result = ["📚 Розклад на тиждень:\n"]
    for day in WEEK_DAYS:
        result.append(get_schedule_for_day(day))
        result.append("")
    return "\n".join(result).strip()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user

    if user:
        add_user(user.id, user.first_name, user.username)
        name = user.first_name or "студенте"
    else:
        name = "студенте"

    text = (
        f"Привіт, {name}! 👋\n\n"
        "Я бот для актуалізації розкладу занять навчальної групи.\n"
        "Обери потрібний пункт меню нижче."
    )
    await update.message.reply_text(text, reply_markup=MAIN_KEYBOARD)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "Доступні команди:\n"
        "/start — головне меню\n"
        "/today — розклад на сьогодні\n"
        "/tomorrow — розклад на завтра\n"
        "/week — розклад на тиждень\n"
        "/all — увесь розклад\n"
        "/stats — статистика підписників\n"
        "/help — допомога"
    )
    await update.message.reply_text(text, reply_markup=MAIN_KEYBOARD)


async def today_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    day = get_today_day()
    await update.message.reply_text(get_schedule_for_day(day), reply_markup=MAIN_KEYBOARD)


async def tomorrow_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    day = get_tomorrow_day()
    await update.message.reply_text(get_schedule_for_day(day), reply_markup=MAIN_KEYBOARD)


async def week_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(get_full_week_schedule(), reply_markup=MAIN_KEYBOARD)


async def all_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(get_full_week_schedule(), reply_markup=MAIN_KEYBOARD)


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    count = get_users_count()
    await update.message.reply_text(
        f"👥 Кількість підписників бота: {count}",
        reply_markup=MAIN_KEYBOARD
    )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (update.message.text or "").strip()

    if text == "Сьогодні":
        await today_command(update, context)
    elif text == "Завтра":
        await tomorrow_command(update, context)
    elif text == "На тиждень":
        await week_command(update, context)
    elif text == "Увесь розклад":
        await all_command(update, context)
    elif text == "Статистика":
        await stats_command(update, context)
    elif text == "Допомога":
        await help_command(update, context)
    else:
        await update.message.reply_text(
            "Я не зрозумів команду. Обери кнопку меню або введи /help.",
            reply_markup=MAIN_KEYBOARD
        )


def main() -> None:
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("today", today_command))
    app.add_handler(CommandHandler("tomorrow", tomorrow_command))
    app.add_handler(CommandHandler("week", week_command))
    app.add_handler(CommandHandler("all", all_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("Бот запущений...")
    app.run_polling()


if __name__ == "__main__":
    main()