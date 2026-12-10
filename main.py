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

BOT_TOKEN = os.getenv("BOT_TOKEN")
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

# --- QORA RO'YXAT (BLACKLIST) ---
BANNED_USERNAMES = ["uz67s"]  # @ belgisisiz yoziladi
BANNED_PHONES = ["+998951651805"]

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
        "price_result": "Minnatdorchilik bildiramiz! 🙏",
        "sb_intro": "🤖 Qanday ish kerakligini tanlang:",
        "btn_bot": "🤖 Bot — 100,000 so'm", "btn_site": "🌐 Sayt — 200,000 so'm",
        "sb_topic": "📌 {kind} uchun asosiy mavzuni tanlang:",
        "st1": "🛒 Online do'kon", "st2": "📰 Yangiliklar", "st3": "🍔 Ovqat yetkazish", "st4": "📚 Ta'lim platformasi", "st5": "💼 Portfolio", "st6": "🎮 Entertainment / O'yin",
        "sb_details": "📝 {kind} haqida ma'lumot kiriting:\n(qanday funksiyalar bo'lishi kerak, kimga mo'ljallangan va h.k.):",
        "ask_contact": "📱 Kontaktingizni yuboring (Pastdagi 'Kontaktni ulashish' tugmasini bosing yoki @username yozing):",
        "btn_share_contact": "📱 Kontaktni ulashish",
        "thanks_contact": "Rahmat! ✅\n\nTez orada siz bilan bog'lanamiz! 📞\n\n\nBoshidan boshlash uchun👇 \n\n /start",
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
        "price_result": "Благодарим вас! 🙏",
        "sb_intro": "🤖 Выберите что нужно:",
        "btn_bot": "🤖 Бот — 100,000 сум", "btn_site": "🌐 Сайт — 200,000 сум",
        "sb_topic": "📌 Выберите основную тему для {kind}:",
        "st1": "🛒 Интернет-магазин", "st2": "📰 Новости", "st3": "🍔 Доставка еды", "st4": "📚 Образование", "st5": "💼 Портфолио", "st6": "🎮 Развлечения / Игры",
        "sb_details": "📝 Введите информацию о {kind}:\n(какие функции нужны, для кого и т.д.):",
        "ask_contact": "📱 Отправьте ваш контакт (Нажмите кнопку 'Поделиться контактом' ниже или напишите @username):",
        "btn_share_contact": "📱 Поделиться контактом",
        "thanks_contact": "Спасибо! ✅\n\nМы скоро с вами свяжемся! 📞 \n\n\nНачнём с самого начала 👇 \n\n /start",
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
        "price_result": "Thank you! 🙏",
        "sb_intro": "🤖 Choose what you need:",
        "btn_bot": "🤖 Bot — 100,000 so'm", "btn_site": "🌐 Website — 200,000 so'm",
        "sb_topic": "📌 Choose main topic for your {kind}:",
        "st1": "🛒 Online store", "st2": "📰 News", "st3": "🍔 Food delivery", "st4": "📚 Education", "st5": "💼 Portfolio", "st6": "🎮 Entertainment / Games",
        "sb_details": "📝 Enter details about the {kind}:\n(what features are needed, target audience, etc.):",
        "ask_contact": "📱 Send your contact (Click 'Share Contact' below or type @username):",
        "btn_share_contact": "📱 Share Contact",
        "thanks_contact": "Thank you! ✅\n\nWe will contact you soon! 📞\n\n\nTo start from the beginning👇 \n\n /start",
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
def kb_contact_admin(lang):
    t = TEXTS[lang]
    username = PERSONAL_USERNAME.replace("@", "")
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t["btn_write_admin"], url=f"https://t.me/{username}")]
    ])

def kb_doc_types(lang):
    t = TEXTS[lang]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t["dt1"], callback_data="dt_1")],
        [InlineKeyboardButton(text=t["dt2"], callback_data="dt_2")],
        [InlineKeyboardButton(text=t["dt3"], callback_data="dt_3")],
        [InlineKeyboardButton(text=t["dt4"], callback_data="dt_4")],
        [InlineKeyboardButton(text=t["dt5"], callback_data="dt_5")],
        [InlineKeyboardButton(text=t["dt6"], callback_data="dt_6")],
        [InlineKeyboardButton(text=t["back"], callback_data="back_main")],
    ])

def kb_pages():
    pages = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50]
    rows, row = [], []
    for p in pages:
        row.append(InlineKeyboardButton(text=str(p), callback_data=f"pg_{p}"))
        if len(row) == 5:
            rows.append(row)
            row = []
    if row: rows.append(row)
    return InlineKeyboardMarkup(inline_keyboard=rows)

def kb_sb_choice(lang):
    t = TEXTS[lang]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t["btn_bot"], callback_data="sb_bot")],
        [InlineKeyboardButton(text=t["btn_site"], callback_data="sb_site")],
        [InlineKeyboardButton(text=t["back"], callback_data="back_main")],
    ])

def kb_sb_topics(lang):
    t = TEXTS[lang]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t["st1"], callback_data="st_1")],
        [InlineKeyboardButton(text=t["st2"], callback_data="st_2")],
        [InlineKeyboardButton(text=t["st3"], callback_data="st_3")],
        [InlineKeyboardButton(text=t["st4"], callback_data="st_4")],
        [InlineKeyboardButton(text=t["st5"], callback_data="st_5")],
        [InlineKeyboardButton(text=t["st6"], callback_data="st_6")],
        [InlineKeyboardButton(text=t["back"], callback_data="back_main")],
    ])

def kb_request_contact(lang):
    t = TEXTS[lang]
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t["btn_share_contact"], request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )

def calc_price(pages: int) -> int:
    if pages <= 30:
        return pages * 2000
    return (30 * 2000) + ((pages - 30) * 1000)

# --- HANDLERLAR ---
@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    # 1. QORA RO'YXATNI TEKSHIRISH
    user_username = message.from_user.username.lower() if message.from_user.username else ""
    
    if user_username in BANNED_USERNAMES:
        await message.answer("Sizni bu botdan foydalanishingiz uchun Ziyovuddin ruxsat bermaydi❌ \n\nAkbar chumo '😂🤣")
        return  # Bot to'xtaydi, boshqa narsa yubormaydi
    
    if message.contact and message.contact.phone_number in BANNED_PHONES:
        await message.answer("Sizni bu botdan foydalanishingiz uchun Ziyovuddin ruxsat bermaydi❌")
        return

    # 2. AGAR BLOKLANMAGAN BO'LSA, ODDIY ISHLAYDI
    await state.clear()
    await state.set_state(S.lang)
    
    if STICKERS_START:
        try:
            for sticker in STICKERS_START:
                await message.answer_sticker(sticker)
                await asyncio.sleep(0.3)
        except Exception as e:
            logging.error(f"Stiker xatosi: {e}")
            
    await message.answer(TEXTS["uz"]["welcome"], reply_markup=kb_lang())
    
@dp.callback_query(F.data.startswith("lang_"))
async def set_lang(cb: CallbackQuery, state: FSMContext):
    lang = cb.data.split("_")[1]
    await state.update_data(lang=lang)
    await state.set_state(S.main_menu)
    await cb.message.edit_text(TEXTS[lang]["lang_set"])
    
    try:
        await cb.message.answer_sticker(STICKER_MENU)
    except Exception as e:
        logging.error(f"Stiker xatosi: {e}")

    await cb.message.answer(TEXTS[lang]["main_menu"], reply_markup=kb_main(lang))
    await cb.answer()

@dp.callback_query(F.data == "back_main")
async def back_main(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await state.set_state(S.main_menu)
    await cb.message.edit_text(TEXTS[lang]["main_menu"], reply_markup=kb_main(lang))
    await cb.answer()
@dp.callback_query(F.data == "main_chat")
async def main_chat(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    
    try:
        await cb.message.answer_sticker(STICKER_CHAT)
    except Exception as e:
        logging.error(f"Stiker xatosi: {e}")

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

    await cb.message.answer(TEXTS[lang]["ask_contact"], reply_markup=kb_request_contact(lang))
    await cb.answer()

@dp.message(S.doc_contact)
async def doc_contact_received(message: Message, state: FSMContext):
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
        <style>
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                display: flex; justify-content: center; align-items: center; 
                height: 100vh; 
                background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); 
                padding: 20px;
            }
            .card { 
                text-align: center; background: white; padding: 50px 40px; 
                border-radius: 24px; box-shadow: 0 15px 35px rgba(0,0,0,0.3); 
                max-width: 450px; width: 100%;
                animation: fadeIn 0.8s ease-in-out;
                }
            @keyframes fadeIn { from { opacity: 0; transform: translateY(-20px); } to { opacity: 1; transform: translateY(0); } }
            .icon { font-size: 60px; margin-bottom: 20px; display: inline-block; }
            h1 { color: #1a202c; margin-bottom: 15px; font-size: 28px; font-weight: 700; }
            p { color: #4a5568; margin-bottom: 35px; font-size: 16px; line-height: 1.6; }
            .btn { 
                display: inline-block; 
                background: linear-gradient(135deg, #0088cc 0%, #005f8f 100%); 
                color: white; padding: 16px 32px; text-decoration: none; 
                border-radius: 12px; font-size: 18px; font-weight: bold;
                transition: all 0.3s ease; box-shadow: 0 6px 20px rgba(0, 136, 204, 0.4);
                width: 100%;
            }
            .btn:hover { transform: translateY(-3px); box-shadow: 0 8px 25px rgba(0, 136, 204, 0.6); }
            .footer { margin-top: 30px; font-size: 13px; color: #a0aec0; }
        </style>
    </head>
    <body>
        <div class="card">
            <span class="icon">👨‍💻</span>
            <h1>Ziyovuddin Admin Bot</h1>
            <p>Sayt va Telegram botlar yaratish bo'yicha buyurtmalar uchun pastdagi tugma orqali botimizga o'ting.</p>
            <a href="https://t.me/ZIYOVUDDINADMIN_bot" class="btn">🤖 Botga O'tish</a>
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
    url = os.environ.get("RENDER_EXTERNAL_URL") or "https://botaka.onrender.com"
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