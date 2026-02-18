import asyncio
import io
import base64
import requests
import qrcode

from aiogram import Bot, Dispatcher, F
from aiogram.types import (
    Message,
    BufferedInputFile,
    ReplyKeyboardMarkup,
    KeyboardButton
    )
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.storage.memory import MemoryStorage


TOKEN = "8217344268:AAHLohQ5wMR6GGPmtTkYKqlJ3iOTQFlOHrU"
IMGBB_API_KEY = "b7a3252cd486fe566e20e05c5e7ed18b"

bot = Bot(token = TOKEN)
dp = Dispatcher(storage = MemoryStorage())


# ---------- STATE ----------
class QRState(StatesGroup):
    waiting_for_text = State()
    waiting_for_photo = State()


# ---------- TUGMALAR ----------
menu_keyboard = ReplyKeyboardMarkup(
    keyboard = [
        [KeyboardButton(text = "MATN 📝")],
        [KeyboardButton(text = "RASM 📷")]
    ],
    resize_keyboard=True
)


# ---------- START ----------
@dp.message(Command("start"))
async def start_handler(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Nimani QR codega aylantirmoqchisiz? 👇",
        reply_markup = menu_keyboard
    )


# ---------- MATN TUGMASI ----------
@dp.message(F.text == "MATN 📝")
async def text_mode(message: Message, state: FSMContext):
    await state.set_state(QRState.waiting_for_text)
    await message.answer("📝 Matn yoki URL yuboring.")


# ---------- RASM TUGMASI ----------
@dp.message(F.text == "RASM 📷")
async def photo_mode(message: Message, state: FSMContext):
    await state.set_state(QRState.waiting_for_photo)
    await message.answer("📷 Rasm yuboring.")


# ---------- MATN QABUL ----------
@dp.message(QRState.waiting_for_text, F.text)
async def generate_qr_text(message: Message, state: FSMContext):
    try:
        img = qrcode.make(message.text)
        buffer = io.BytesIO()
        img.save(buffer, format = "PNG")

        qr_file = BufferedInputFile(buffer.getvalue(), filename = "qr.png")

        await message.answer_photo(
            photo = qr_file,
            caption = "QR code yaratildi 📝✅"
        )

        await state.clear()

    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}")


# ---------- RASM QABUL ----------
@dp.message(QRState.waiting_for_photo, F.photo)
async def generate_qr_photo(message: Message, state: FSMContext):
    try:
        photo = message.photo[-1]
        file = await bot.get_file(photo.file_id)
        file_bytes = await bot.download_file(file.file_path)

        encoded = base64.b64encode(file_bytes.read())

        response = requests.post(
            "https://api.imgbb.com/1/upload",
            data = {
                "key": IMGBB_API_KEY,
                "image": encoded
            }
        )

        image_url = response.json()["data"]["url"]

        img = qrcode.make(image_url)
        buffer = io.BytesIO()
        img.save(buffer, format = "PNG")

        qr_file = BufferedInputFile(buffer.getvalue(), filename = "qr.png")

        await message.answer_photo(
            photo = qr_file,
            caption = "Rasm QR codega aylantirildi 📷✅"
        )

        await state.clear()

    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}")


# ---------- MAIN ----------
async def main():
    print("BOT ISHGA TUSHDI 🚀")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())