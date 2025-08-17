from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor
import asyncio

TOKEN = "8465509575:AAGIPDK02ShFnS_wWw5ngvyDL6l8A7P84Ak"
bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

@dp.message_handler(commands=['start'])
async def start(msg: types.Message):
    await msg.answer("👋 Привіт! Заробляй, підписуючись на канали!")
    await msg.answer("Щоб отримати бали, підписуйся на спонсорські канали та надсилай підтвердження.")

@dp.message_handler(commands=['balance'])
async def balance(msg: types.Message):
    await msg.answer("Ваш баланс: 0.50 ₴")  # Тут можна підключити реальні дані

@dp.message_handler(commands=['withdraw'])
async def withdraw(msg: types.Message):
    await msg.answer("Щоб замовити виплату, напишіть адміну: @olegivichh")

@dp.message_handler(commands=['add_channel'])
async def add_channel(msg: types.Message):
    await msg.answer("Введіть посилання на канал для додавання:")

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
