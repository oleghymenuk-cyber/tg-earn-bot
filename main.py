
import logging
from aiogram import Bot, Dispatcher, executor, types
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
import sqlite3
from config import TOKEN, ADMIN_ID

# Логування
logging.basicConfig(level=logging.INFO)

# Ініціалізація
bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

# Підключення до БД
conn = sqlite3.connect("db.sqlite3")
cursor = conn.cursor()

# Створення таблиць
cursor.execute("""CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    balance INTEGER DEFAULT 0
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS channels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    link TEXT
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS withdrawals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    username TEXT,
    balance INTEGER
)""")

conn.commit()

# Кнопки
def get_channels_keyboard():
    kb = InlineKeyboardMarkup(row_width=1)
    cursor.execute("SELECT link FROM channels")
    for (link,) in cursor.fetchall():
        kb.add(InlineKeyboardButton("Підписатися", url=link))
    kb.add(InlineKeyboardButton("Я підписався ✅", callback_data="check_subs"))
    return kb

@dp.message_handler(commands=["start"])
async def start(msg: types.Message):
    user_id = msg.from_user.id
    cursor.execute("INSERT OR IGNORE INTO users (id) VALUES (?)", (user_id,))
    conn.commit()
    await msg.answer("👋 Привіт! Заробляй, підписуючись на канали!
Кожна підписка — 1 бал (0.50 грн).", reply_markup=get_channels_keyboard())

@dp.callback_query_handler(lambda c: c.data == "check_subs")
async def check_subs(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    cursor.execute("SELECT link FROM channels")
    channels = cursor.fetchall()
    passed = 0
    for (link,) in channels:
        username = link.replace("https://t.me/", "")
        try:
            member = await bot.get_chat_member(username, user_id)
            if member.status in ["member", "creator", "administrator"]:
                passed += 1
        except:
            continue

    if passed == len(channels):
        cursor.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (passed, user_id))
        conn.commit()
        await callback.message.answer(f"✅ Ви підписалися на всі канали!
+{passed} бал(ів) нараховано.")
    else:
        await callback.message.answer("❗ Ви ще не підписалися на всі канали.")
    await callback.answer()

@dp.message_handler(commands=["balance"])
async def balance(msg: types.Message):
    user_id = msg.from_user.id
    cursor.execute("SELECT balance FROM users WHERE id = ?", (user_id,))
    balance = cursor.fetchone()[0]
    await msg.answer(f"💰 Ваш баланс: {balance} бал(ів) ({balance * 0.5:.2f} грн)")

@dp.message_handler(commands=["withdraw"])
async def withdraw(msg: types.Message):
    user_id = msg.from_user.id
    username = msg.from_user.username or "NoUsername"
    cursor.execute("SELECT balance FROM users WHERE id = ?", (user_id,))
    balance = cursor.fetchone()[0]
    if balance >= 2:
        cursor.execute("INSERT INTO withdrawals (user_id, username, balance) VALUES (?, ?, ?)", (user_id, username, balance))
        cursor.execute("UPDATE users SET balance = 0 WHERE id = ?", (user_id,))
        conn.commit()
        await msg.answer("📤 Заявку на вивід надіслано адміну. Очікуйте виплату.")
        await bot.send_message(ADMIN_ID, f"💸 Заявка на вивід від @{username}:
Сума: {balance * 0.5:.2f} грн")
    else:
        await msg.answer("❗ Мінімальна сума для виводу — 2 бали (1 грн).")

@dp.message_handler(commands=["add_channel"])
async def add_channel(msg: types.Message):
    if msg.from_user.id != ADMIN_ID:
        return
    try:
        parts = msg.text.split(" ", 1)
        link = parts[1]
        cursor.execute("INSERT INTO channels (link) VALUES (?)", (link,))
        conn.commit()
        await msg.reply("✅ Канал додано.")
    except:
        await msg.reply("❗ Використання: /add_channel https://t.me/назва_каналу")

@dp.message_handler(commands=["withdrawals"])
async def view_withdrawals(msg: types.Message):
    if msg.from_user.id != ADMIN_ID:
        return
    cursor.execute("SELECT username, balance FROM withdrawals ORDER BY id DESC LIMIT 10")
    data = cursor.fetchall()
    text = "📋 Останні заявки на вивід:

"
    for user, bal in data:
        text += f"@{user}: {bal * 0.5:.2f} грн
"
    await msg.answer(text)

if __name__ == "__main__":
    executor.start_polling(dp)
