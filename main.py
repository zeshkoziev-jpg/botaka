import os
import asyncio
import logging
import threading
import aiohttp
from flask import Flask
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

# --- SOZLAMALAR ---
load_dotenv()

BOT_TOKEN = os.getenv ("BOT_TOKEN")
PERSONAL_USERNAME = os.getenv("PERSONAL_USERNAME", "@IT_Ziyovuddin")
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", 0))

# --- STIKERLAR ---
STICKERS_START = [
    "CAACAgIAAxkBAAFYpFhrD3v_7sBsd2q638E7VB4yj7d7mgACNrUAAvG3aEiPZ9W99hWz8j0E",
    "CAACAgIAAxkBAAFYqcFrECGx5DbJa48ppa4asvvuuhC-XgACqbAAAkR7cUgNwbuazs422z0E",
    "CAACAgIAAxkBAAFYqcVrECG1e3OdWZbGEQN3THeTlySfKwACB7IAAiH8cEhPlg-6KTSgDj0E"
]
STICKER_MENU = "CAACAgIAAxkBAAFYqddrECL6jz6ZVdj_XZi4v9Er2-PnMwACLKIAAsIceEjyaykpKejGoz0E"
STICKER_CONTACT = "CAACAgIAAxkBAAFYqiFrECm1q4WpeSvYYecHJenWnowTGQACH6AAAocCcUjrRTdOEvVN8z0E"
STICKER_THANKS = "CAACAgIAAxkBAAFYqilrECocOUWxcpvSRSybf6PPiAHX-wACra4AAtf7gUjEZFodL2xwsT0E"
STICKER_CHAT = "CAACAgIAAxkBAAFYtA1rEVxQlvBE0KVsucpwEcxik-uHoQAC97QAAoD9kEi0Bvqun9pl9z0E"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# --- TARJIMALAR ---
TEXTS = {
    "uz": {
        "welcome": "Assalomu alaykum! 👋\n\nBotimizga xush kelibsiz!\nIltimos, tilni tanlang:",
        "lang_set": "✅ Til o'zgartirildi: O'zbek 🇺🇿",
        "main_menu": "👇 Quyidagi bo'limlardan birini tanlang:",
        "btn_docs": "📄 Hujjatli ishlar", "btn_chat": "💬 Shaxsiy suhbat", "btn_site_bot": "💻 Sayt va Bot",
        "chat_msg": "📞 Mening shaxsiy akkauntim. Quyidagi tugma orqali to'g'ridan-to'g'ri yozishingiz mumkin:",
        "btn_write_admin": "💬 Admin bilan yozishish",
        "doc_types": "📑 Hujjat turini tanlang:",
        "dt1": "📝 Referat", "dt2": "📚 Kurs ishi", "dt3": "🎓 Diplom ishi", "dt4": "📋 Mustaqil ish", "dt5": "📊 Taqdimot", "dt6": "✍️ Insho",
        "doc_topic": "✍️ Asosiy mavzuni kiriting:",
        "doc_price_info": "💵 Bitta varaq narxi — 2000 so'm.\n⚠️ Agar varaqlar soni 30 tadan oshsa, dastlabki 30 tasi 2000 so'mdan, qolganlari 1000 so'mdan hisoblanadi.",
        "doc_pages": "📄 Varaqlar sonini tanlang:",
        "price_result": "💰 Taxminiy narx: {price:,} so'm\n\nMinnatdorchilik bildiramiz! 🙏",
        "sb_intro": "🤖 Qanday ish kerakligini tanlang:",
        "btn_bot": "🤖 Bot — 100,000 so'm", "btn_site": "🌐 Sayt — 200,000 so'm",
        "sb_topic": "📌 {kind} uchun asosiy mavzuni tanlang:",
        "st1": "🛒 Online do'kon", "st2": "📰 Yangiliklar", "st3": "🍔 Ovqat yetkazish", "st4": "📚 Ta'lim platformasi", "st5": "💼 Portfolio", "st6": "🎮 Entertainment / O'yin",
        "sb_details": "📝 {kind} haqida ma'lumot kiriting:\n(qanday funksiyalar bo'lishi kerak, kimga mo'ljallangan va h.k.):",
        "ask_contact": "📱 Kontaktingizni yuboring (Pastdagi 'Kontaktni ulashish' tugmasini bosing yoki @username yozing):",
        "btn_share_contact": "📱 Kontaktni ulashish",
        "thanks_contact": "Rahmat! ✅\n\nTez orada siz bilan bog'lanamiz! 📞",
        "back": "⬅️ Orqaga", "kind_bot": "Bot", "kind_site": "Sayt"
    },
    "ru": {
        "welcome": "Здравствуйте! 👋\n\nДобро пожаловать в наш бот!\nПожалуйста, выберите язык:",
        "lang_set": "✅ Язык изменён: Русский 🇷🇺",
        "main_menu": "👇 Выберите один из разделов:",
        "btn_docs": "📄 Документы", "btn_chat": "💬 Личный чат", "btn_site_bot": "💻 Сайт и Бот",
        "chat_msg": "📞 Мой личный аккаунт. Нажмите кнопку ниже, чтобы написать мне напрямую:",
        "btn_write_admin": "💬 Написать админу",
        "doc_types": "📑 Выберите тип документа:",
        "dt1": "📝 Реферат", "dt2": "📚 Курсовая", "dt3": "🎓 Дипломная", "dt4": "📋 Самостоятельная", "dt5": "📊 Презентация", "dt6": "✍️ Эссе",
        "doc_topic": "✍️ Введите основную тему:",
        "doc_price_info": "💵 Стоимость одного листа — 2000 сум.\n⚠️ Если листов больше 30, первые 30 считаются по 2000 сум, остальные по 1000 сум.",
        "doc_pages": "📄 Выберите количество листов:",
        "price_result": "💰 Примерная цена: {price:,} сум\n\nБлагодарим вас! 🙏",
        "sb_intro": "🤖 Выберите что нужно:",
        "btn_bot": "🤖 Бот — 100,000 сум", "btn_site": "🌐 Сайт — 200,000 сум",
        "sb_topic": "📌 Выберите основную тему для {kind}:",
        "st1": "🛒 Интернет-магазин", "st2": "📰 Новости", "st3": "🍔 Доставка еды", "st4": "📚 Образование", "st5": "💼 Портфолио", "st6": "🎮 Развлечения / Игры",
        "sb_details": "📝 Введите информацию о {kind}:\n(какие функции нужны, для кого и т.д.):",
        "ask_contact": "📱 Отправьте ваш контакт (Нажмите кнопку 'Поделиться контактом' ниже или напишите @username):",
        "btn_share_contact": "📱 Поделиться контактом",
        "thanks_contact": "Спасибо! ✅\n\nМы скоро с вами свяжемся! 📞",
        "back": "⬅️ Назад", "kind_bot": "бота", "kind_site": "сайта"
    },
    "en": {
        "welcome": "Hello! 👋\n\nWelcome to our bot!\nPlease choose a language:",
        "lang_set": "✅ Language changed: English 🇬🇧",
        "main_menu": "👇 Choose one of the sections:",
        "btn_docs": "📄 Documents", "btn_chat": "💬 Personal chat", "btn_site_bot": "💻 Website & Bot",
        "chat_msg": "📞 My personal account. Click the button below to message me directly:",
        "btn_write_admin": "💬 Message Admin",
        "doc_types": "📑 Choose document type:",
        "dt1": "📝 Essay/Referat", "dt2": "📚 Coursework", "dt3": "🎓 Thesis", "dt4": "📋 Independent work", "dt5": "📊 Presentation", "dt6": "✍️ Essay",
        "doc_topic": "✍️ Enter the main topic:",
        "doc_price_info": "💵 Price per page — 2000 so'm.\n⚠️ If pages > 30, first 30 cost 2000 each, the rest cost 1000 each.",
        "doc_pages": "📄 Choose the number of pages:",
        "price_result": "💰 Estimated price: {price:,} so'm\n\nThank you! 🙏",
        "sb_intro": "🤖 Choose what you need:",
        "btn_bot": "🤖 Bot — 100,000 so'm", "btn_site": "🌐 Website — 200,000 so'm",
        "sb_topic": "📌 Choose main topic for your {kind}:",
        "st1": "🛒 Online store", "st2": "📰 News", "st3": "🍔 Food delivery", "st4": "📚 Education", "st5": "💼 Portfolio", "st6": "🎮 Entertainment / Games",
        "sb_details": "📝 Enter details about the {kind}:\n(what features are needed, target audience, etc.):",
        "ask_contact": "📱 Send your contact (Click 'Share Contact' below or type @username):",
        "btn_share_contact": "📱 Share Contact",
        "thanks_contact": "Thank you! ✅\n\nWe will contact you soon! 📞",
        "back": "⬅️ Back", "kind_bot": "bot", "kind_site": "website"
    },
}

# --- HOLATLAR ---
class S(StatesGroup):
    lang = State(); main_menu = State(); doc_type = State(); doc_topic = State()
    doc_pages = State(); doc_contact = State(); sb_choice = State(); sb_topic = State()
    sb_details = State(); sb_contact = State()

# --- KLAVIATURALAR ---
def kb_lang(): 
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🇺🇿 O'zbek", callback_data="lang_uz"),
        InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
        InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en"),
    ]])

def kb_main(lang):
    t = TEXTS[lang]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t["btn_docs"], callback_data="ord_docs")],
        [InlineKeyboardButton(text=t["btn_chat"], callback_data="main_chat")],
        [InlineKeyboardButton(text=t["btn_site_bot"], callback_data="ord_sb")],
    ])
    
@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(S.lang)
    
    # Stikerlarni ketma-ket yuborish
    if STICKERS_START:
        try:
            for sticker in STICKERS_START:
                await message.answer_sticker(sticker)
                await asyncio.sleep(0.3)
        except Exception as e:
            logging.error(f"Stiker xatosi: {e}")
            
    await message.answer(TEXTS["uz"]["welcome"], reply_markup=kb_lang())
    
    # --- SHAXSIY SUHBAT (1-vazifa) ---
@dp.callback_query(F.data == "main_chat")
async def main_chat(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    
    try:
        await cb.message.answer_sticker(STICKER_CHAT)
    except Exception as e:
        logging.error(f"Stiker xatosi: {e}")

    # Tugma orqali shaxsiy akkauntga yo'naltirish
    await cb.message.answer(TEXTS[lang]["chat_msg"], reply_markup=kb_contact_admin(lang))
    await cb.answer()

# --- HUJJATLI ISHLAR ---
@dp.callback_query(F.data == "ord_docs")
async def ord_docs(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await state.set_state(S.doc_type)
    await cb.message.edit_text(TEXTS[lang]["doc_types"], reply_markup=kb_doc_types(lang))
    await cb.answer()

@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(S.lang)
    
    # Stikerlarni ketma-ket yuborish
    if STICKERS_START:
        try:
            for sticker in STICKERS_START:
                await message.answer_sticker(sticker)
                await asyncio.sleep(0.3)
        except Exception as e:
            logging.error(f"Stiker xatosi: {e}")
            
    await message.answer(TEXTS["uz"]["welcome"], reply_markup=kb_lang())


@dp.callback_query(F.data.startswith("dt_"))
async def doc_type_chosen(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    idx = cb.data.split("_")[1]
    await state.update_data(doc_type=TEXTS[lang][f"dt{idx}"])
    await state.set_state(S.doc_topic)
    await cb.message.edit_text(TEXTS[lang]["doc_topic"])
    await cb.answer()

@dp.message(S.doc_topic)
async def doc_topic_received(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await state.update_data(doc_topic=message.text)
    await state.set_state(S.doc_pages)
    await message.answer(TEXTS[lang]["doc_price_info"] + "\n\n" + TEXTS[lang]["doc_pages"], reply_markup=kb_pages())

@dp.callback_query(F.data.startswith("pg_"))
async def pages_chosen(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    pages = int(cb.data.split("_")[1])
    price = calc_price(pages)
    await state.update_data(pages=pages, price=price)
    await state.set_state(S.doc_contact)
    await cb.message.edit_text(TEXTS[lang]["price_result"].format(price=price))
    
    try:
        await cb.message.answer_sticker(STICKER_CONTACT)
    except Exception as e:
        logging.error(f"Stiker xatosi: {e}")

    # Pastki klaviatura orqali kontakt so'rash (2-vazifa)
    await cb.message.answer(TEXTS[lang]["ask_contact"], reply_markup=kb_request_contact(lang))
    await cb.answer()

@dp.message(S.doc_contact)
async def doc_contact_received(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    
    # Kontaktni olish (tugmami yoki matn orqalimi tekshiramiz)
    if message.contact:
        contact = message.contact.phone_number
    else:
        contact = message.text
    
    await state.update_data(contact=contact)
    data = await state.get_data()
    
    # Klaviaturani o'chirib, rahmat aytamiz
    await message.answer(TEXTS[lang]["thanks_contact"], reply_markup=ReplyKeyboardRemove())
    
    try:
        await message.answer_sticker(STICKER_THANKS)
    except Exception as e:
        logging.error(f"Stiker xatosi: {e}")
    
    admin_text = (
        "🔔 <b>YANGI BUYURTMA — HUJJAT</b>\n\n"
        f"👤 Mijoz: @{message.from_user.username or 'yo_q'} (ID: <code>{message.from_user.id}</code>)\n"
        f"🌐 Til: {lang}\n\n"
        f"📑 Hujjat turi: <b>{data.get('doc_type')}</b>\n"
        f"✍️ Mavzu: {data.get('doc_topic')}\n"
        f"📄 Varaqlar: {data.get('pages')}\n"
        f"💰 Narx: {data.get('price'):,} so'm\n"
        f"📱 Kontakt: {contact}"
    )
    try:
        await bot.send_message(ADMIN_CHAT_ID, admin_text, parse_mode="HTML")
    except Exception as e:
        logging.error(f"Admin ga yuborishda xatolik: {e}")
    await state.clear()

# --- SAYT VA BOT ---
@dp.callback_query(F.data == "ord_sb")
async def ord_sb(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await state.set_state(S.sb_choice)
    await cb.message.edit_text(TEXTS[lang]["sb_intro"], reply_markup=kb_sb_choice(lang))
    await cb.answer()
    # --- SHAXSIY SUHBAT (1-vazifa) ---
@dp.callback_query(F.data == "main_chat")
async def main_chat(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    
    try:
        await cb.message.answer_sticker(STICKER_CHAT)
    except Exception as e:
        logging.error(f"Stiker xatosi: {e}")

    # Tugma orqali shaxsiy akkauntga yo'naltirish
    await cb.message.answer(TEXTS[lang]["chat_msg"], reply_markup=kb_contact_admin(lang))
    await cb.answer()

# --- HUJJATLI ISHLAR ---
@dp.callback_query(F.data == "ord_docs")
async def ord_docs(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await state.set_state(S.doc_type)
    await cb.message.edit_text(TEXTS[lang]["doc_types"], reply_markup=kb_doc_types(lang))
    await cb.answer()

@dp.callback_query(F.data.startswith("dt_"))
async def doc_type_chosen(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    idx = cb.data.split("_")[1]
    await state.update_data(doc_type=TEXTS[lang][f"dt{idx}"])
    await state.set_state(S.doc_topic)
    await cb.message.edit_text(TEXTS[lang]["doc_topic"])
    await cb.answer()

@dp.message(S.doc_topic)
async def doc_topic_received(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await state.update_data(doc_topic=message.text)
    await state.set_state(S.doc_pages)
    await message.answer(TEXTS[lang]["doc_price_info"] + "\n\n" + TEXTS[lang]["doc_pages"], reply_markup=kb_pages())

@dp.callback_query(F.data.startswith("pg_"))
async def pages_chosen(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    pages = int(cb.data.split("_")[1])
    price = calc_price(pages)
    await state.update_data(pages=pages, price=price)
    await state.set_state(S.doc_contact)
    await cb.message.edit_text(TEXTS[lang]["price_result"].format(price=price))
    
    try:
        await cb.message.answer_sticker(STICKER_CONTACT)
    except Exception as e:
        logging.error(f"Stiker xatosi: {e}")

    # Pastki klaviatura orqali kontakt so'rash (2-vazifa)
    await cb.message.answer(TEXTS[lang]["ask_contact"], reply_markup=kb_request_contact(lang))
    await cb.answer()

@dp.message(S.doc_contact)
async def doc_contact_received(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    
    # Kontaktni olish (tugmami yoki matn orqalimi tekshiramiz)
    if message.contact:
        contact = message.contact.phone_number
    else:
        contact = message.text
    
    await state.update_data(contact=contact)
    data = await state.get_data()
    
    # Klaviaturani o'chirib, rahmat aytamiz
    await message.answer(TEXTS[lang]["thanks_contact"], reply_markup=ReplyKeyboardRemove())
    
    try:
        await message.answer_sticker(STICKER_THANKS)
    except Exception as e:
        logging.error(f"Stiker xatosi: {e}")
    
    admin_text = (
        "🔔 <b>YANGI BUYURTMA — HUJJAT</b>\n\n"
        f"👤 Mijoz: @{message.from_user.username or 'yo_q'} (ID: <code>{message.from_user.id}</code>)\n"
        f"🌐 Til: {lang}\n\n"
        f"📑 Hujjat turi: <b>{data.get('doc_type')}</b>\n"
        f"✍️ Mavzu: {data.get('doc_topic')}\n"
        f"📄 Varaqlar: {data.get('pages')}\n"
        f"💰 Narx: {data.get('price'):,} so'm\n"
        f"📱 Kontakt: {contact}"
    )
    try:
        await bot.send_message(ADMIN_CHAT_ID, admin_text, parse_mode="HTML")
    except Exception as e:
        logging.error(f"Admin ga yuborishda xatolik: {e}")
    await state.clear()

# --- SAYT VA BOT ---
@dp.callback_query(F.data == "ord_sb")
async def ord_sb(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await state.set_state(S.sb_choice)
    await cb.message.edit_text(TEXTS[lang]["sb_intro"], reply_markup=kb_sb_choice(lang))
    await cb.answer()
@dp.callback_query(F.data.in_({"sb_bot", "sb_site"}))
async def sb_kind_chosen(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    kind_key = "kind_bot" if cb.data == "sb_bot" else "kind_site"
    kind_name = TEXTS[lang][kind_key]
    price = 100000 if cb.data == "sb_bot" else 200000
    await state.update_data(kind=kind_name, base_price=price)
    await state.set_state(S.sb_topic)
    await cb.message.edit_text(TEXTS[lang]["sb_topic"].format(kind=kind_name), reply_markup=kb_sb_topics(lang))
    await cb.answer()

@dp.callback_query(F.data.startswith("st_"))
async def sb_topic_chosen(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    idx = cb.data.split("_")[1]
    await state.update_data(topic=TEXTS[lang][f"st{idx}"])
    kind = data.get("kind", "")
    await state.set_state(S.sb_details)
    await cb.message.edit_text(TEXTS[lang]["sb_details"].format(kind=kind))
    await cb.answer()

@dp.message(S.sb_details)
async def sb_details_received(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await state.update_data(details=message.text)
    await state.set_state(S.sb_contact)
    
    try:
        await message.answer_sticker(STICKER_CONTACT)
    except Exception as e:
        logging.error(f"Stiker xatosi: {e}")

    # Pastki klaviatura orqali kontakt so'rash (2-vazifa)
    await message.answer(TEXTS[lang]["ask_contact"], reply_markup=kb_request_contact(lang))

@dp.message(S.sb_contact)
async def sb_contact_received(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    
    if message.contact:
        contact = message.contact.phone_number
    else:
        contact = message.text
        
    await state.update_data(contact=contact)
    data = await state.get_data()
    
    await message.answer(TEXTS[lang]["thanks_contact"], reply_markup=ReplyKeyboardRemove())

    try:
        await message.answer_sticker(STICKER_THANKS)
    except Exception as e:
        logging.error(f"Stiker xatosi: {e}")

    admin_text = (
        f"🔔 <b>YANGI BUYURTMA — {data.get('kind','').upper()}</b>\n\n"
        f"👤 Mijoz: @{message.from_user.username or 'yo_q'} (ID: <code>{message.from_user.id}</code>)\n"
        f"🌐 Til: {lang}\n\n"
        f"🤖 Tur: <b>{data.get('kind')}</b>\n"
        f"📌 Mavzu: {data.get('topic')}\n"
        f"💰 Narx: {data.get('base_price'):,} so'm\n"
        f"📝 Ma'lumot: {data.get('details')}\n"
        f"📱 Kontakt: {contact}"
    )
    try:
        await bot.send_message(ADMIN_CHAT_ID, admin_text, parse_mode="HTML")
    except Exception as e:
        logging.error(f"Admin ga yuborishda xatolik: {e}")
    await state.clear()
    


# ============================================================
# RENDER UCHUN VEB-SAYT VA TUGMA
# ============================================================
app = Flask(__name__)

@app.route('/')
def index():
    html_content = """
    <!DOCTYPE html>
    <html lang="uz">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Admin Bot</title>
        <style> .logo {
        width: 120px;
        height: 120px;
        margin-bottom: 30px;
        border-radius: 25px;
    }

    h1 {
        font-size: 32px;
        margin-bottom: 20px;
    }

    .description {
        font-size: 19px;
        margin-bottom: 30px;
    }

    .bot-button {
        min-height: 75px;
        font-size: 23px;
        border-radius: 25px;
        gap: 15px;
    }

    .bot-button img {
        width: 35px;
        height: 35px;
    }

    .footer {
        font-size: 15px;
        gap: 12px;
        margin-top: 30px;
    }

    .footer::before,
    .footer::after {
        width: 35px;
    }
}

@media (max-width: 380px) {

    .container {
        padding: 35px 18px;
    }

    h1 {
        font-size: 27px;
    }

    .description {
        font-size: 17px;
    }

    .bot-button {
        font-size: 20px;
    }
}</style>
    </head>
    <body>
        <div class="card">
            <span class="icon">👨‍💻</span>
            <h1>Ziyovuddin Admin Bot</h1>
            <p>Sayt va Telegram botlar yaratish bo'yicha buyurtmalar uchun pastdagi tugma orqali botimizga o'ting.</p>
            <a href="https://t.me/botbekziyovuddin_bot" class="btn">🤖 Botga O'tish</a>
            <div class="footer">Tez va sifatli xizmat kafolatlanadi</div>
        </div>
    </body>
    </html>
    """
    return html_content

def run_web_server():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

# ============================================================
# O'Z-O'ZINI UYG'OTISH (SELF-PING)
# ============================================================
async def keep_alive():
    url = os.environ.get("RENDER_EXTERNAL_URL") or "https://botbek-2.onrender.com"
    await asyncio.sleep(60) 
    while True:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    print(f"📡 Self-ping holati: {response.status}")
        except Exception as e:
            print(f"❌ Self-ping xatosi: {e}")
        await asyncio.sleep(600) 

# ============================================================
# ISHGA TUSHIRISH
# ============================================================
async def main():
    print("🤖 Bot ishga tushmoqda...")
    asyncio.create_task(keep_alive()) 
    
    await bot.delete_webhook(drop_pending_updates=True) 
    await dp.start_polling(bot)

if __name__ == "__main__":
    threading.Thread(target=run_web_server, daemon=True).start()
    asyncio.run(main())
    