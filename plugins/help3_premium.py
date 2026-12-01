import re
import ssl
import json
import asyncio
import urllib.request
from pyrogram import Client, filters, enums
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

API_KEY = "AQ.Ab8RN6JeowBKuSlWz77fcJpKINPZug_b8dlI3B8JmWHi3csVDQ"
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

AFK_USERS = {}

def send_colored_telegram_msg(bot_token, chat_id, text, keyboard_rows):
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = json.dumps({
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
        "reply_markup": {"inline_keyboard": keyboard_rows}
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10, context=CTX) as resp:
        return json.loads(resp.read().decode("utf-8"))

def gemini_premium_query(prompt, max_tokens=1500):
    body = {
        "contents": [{"role": "user", "parts": [{"text": f"Current Year: 2026.\n{prompt}"}]}],
        "tools": [{"google_search": {}}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": max_tokens}
    }
    payload = json.dumps(body).encode("utf-8")
    headers = {"Content-Type": "application/json", "x-goog-api-key": API_KEY.strip()}

    for model in ["gemini-2.5-flash", "gemini-2.0-flash"]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            req = urllib.request.Request(url, data=payload, headers=headers)
            with urllib.request.urlopen(req, timeout=18, context=CTX) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except:
            continue
    return None

def get_help3_text():
    return (
        "🎓 <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ • sᴛᴜᴅʏ, ᴀɪ & ᴘʀᴇᴍɪᴜᴍ (ʜᴇʟᴘ 3) 」</b> 👑\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        "📚 <b>1. sᴛᴜᴅʏ & ᴇxᴀᴍ ᴍᴀsᴛᴇʀ :</b>\n"
        "• <code>/cquiz [topic] [1-50]</code> — Live Interactive Quiz Polls\n"
        "• <code>/notes [topic]</code> — Exam-Oriented Short Notes\n"
        "• <code>/ytsum [yt_link]</code> — YouTube Video Summary & Notes\n"
        "• <code>/gk [topic]</code> — Top 15 SSC/Exam GK-GS One-Liners\n"
        "• <code>/formula [chapter]</code> — Complete Formula & Trick Sheet\n"
        "• <code>/flash [topic]</code> — Spoiler Revision Flashcards\n"
        "• <code>/timer [minutes]</code> — Focus Study Timer\n\n"
        "🧠 <b>2. ɴᴇᴡ ᴘʀᴇᴍɪᴜᴍ ᴇxᴀᴍ ᴛᴏᴏʟs :</b>\n"
        "• <code>/solve [question]</code> — Step-by-Step Math/Science Solver\n"
        "• <code>/pyq [exam/topic]</code> — Previous Year Questions + Tricks\n"
        "• <code>/diff [A vs B]</code> — Crystal-Clear Difference Comparison\n"
        "• <code>/vocab</code> — Daily 5 SSC English Vocab + Hindi Tricks\n"
        "• <code>/define [word]</code> — Easy Hindi/English Meaning\n"
        "• <code>/essay [topic]</code> — Exam Essay / Letter Writer\n\n"
        "⚡ <b>3. ʟɪᴠᴇ ɢᴏᴏɢʟᴇ ᴀɪ & sᴍᴀʀᴛ ᴜᴛɪʟɪᴛɪᴇs :</b>\n"
        "• <code>/ask</code> | <code>/ai</code> — Live 2026 Google-Grounded AI\n"
        "• <code>/news [topic]</code> — Live Breaking News & Current Affairs\n"
        "• <code>/weather [city]</code> — Live Mausam & Temperature\n"
        "• <code>/tr [lang] [text]</code> — Instant Language Translator\n"
        "• <code>/qr [link/text]</code> — HD QR Code Generator\n"
        "• <code>/calc [math]</code> — Fast Calculator\n"
        "• <code>/poll [Q | Opt1 | Opt2]</code> — Custom Group Voting Poll\n"
        "• <code>/afk [reason]</code> — Smart Auto-Reply AFK Mode\n"
        "• <code>/tagall</code> | <code>/stoptag</code> — Admin-Only Mention All\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
        "👑 <i>ᴘᴏᴡᴇʀᴇᴅ ʙʏ ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ (@THAKUR_YUVII)</i>"
    )

def get_help3_colored_rows():
    return [
        [
            {"text": "🧠 ǫᴜɪᴢ & ɴᴏᴛᴇs ɢᴜɪᴅᴇ", "callback_data": "open_study_help", "style": "primary"},
            {"text": "⚡ ʟɪᴠᴇ ᴀɪ & ᴛᴏᴏʟs", "callback_data": "open_ai_tools_help", "style": "success"}
        ],
        [
            {"text": "👑 ʀᴏʏᴀʟ ᴏᴡɴᴇʀ", "callback_data": "open_owner_card", "style": "primary"},
            {"text": "💬 sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ", "url": "https://t.me/+2gBx8WQed8o3MTlk", "style": "success"}
        ],
        [
            {"text": "🗑️ ᴄʟᴏsᴇ ᴍᴇɴᴜ", "callback_data": "close_help3", "style": "danger"}
        ]
    ]


@Client.on_message(filters.command(["help3", "viphelp", "newhelp"], prefixes=["/", "!"]) & ~filters.forwarded, group=-2)
async def help3_cmd(client: Client, message: Message):
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, send_colored_telegram_msg, client.bot_token, message.chat.id, get_help3_text(), get_help3_colored_rows())
    message.stop_propagation()

@Client.on_callback_query(filters.regex("^(open_help3|open_study_help|open_ai_tools_help|open_owner_card|close_help3)$"))
async def help3_callbacks(client: Client, cq: CallbackQuery):
    data = cq.data
    loop = asyncio.get_event_loop()
    if data == "close_help3":
        await cq.message.delete()
    elif data == "open_help3":
        await loop.run_in_executor(None, send_colored_telegram_msg, client.bot_token, cq.message.chat.id, get_help3_text(), get_help3_colored_rows())
        await cq.answer("👑 ʜᴇʟᴘ 3 • ᴘʀᴇᴍɪᴜᴍ sᴜɪᴛᴇ ᴏᴘᴇɴᴇᴅ!")
    elif data == "open_study_help":
        txt = (
            "🎓 <b>「 sᴛᴜᴅʏ & ᴇxᴀᴍ ǫᴜɪᴄᴋ ᴇxᴀᴍᴘʟᴇs 」</b>\n"
            "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
            "• <code>create a 12th class chemistry 10 quizzes</code>\n"
            "• <code>/cquiz gk gs 25</code> (Max 50)\n"
            "• <code>/notes Mughal Empire</code>\n"
            "• <code>/ytsum [YouTube Link]</code>\n"
            "• <code>/solve Find derivative of x^3 + 5x</code>\n"
            "• <code>/pyq SSC CGL Polity</code>\n"
            "• <code>/diff Mitosis vs Meiosis</code>\n"
            "• <code>/vocab</code> | <code>/formula Trigonometry</code>"
        )
        rows = [[{"text": "⬅️ ʙᴀᴄᴋ ᴛᴏ ʜᴇʟᴘ 3", "callback_data": "open_help3", "style": "primary"}]]
        await loop.run_in_executor(None, send_colored_telegram_msg, client.bot_token, cq.message.chat.id, txt, rows)
        await cq.answer()
    elif data == "open_ai_tools_help":
        txt = (
            "⚡ <b>「 ʟɪᴠᴇ 2026 ᴀɪ & ᴛᴏᴏʟs ᴇxᴀᴍᴘʟᴇs 」</b>\n"
            "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
            "• <code>/ask Us president name</code> (Live Google Search)\n"
            "• <code>/news India current affairs</code>\n"
            "• <code>/weather Delhi</code>\n"
            "• <code>/tr hi How are you?</code>\n"
            "• <code>/qr https://t.me/THAKUR_YUVII</code>\n"
            "• <code>/poll Kal kaunsa test ho? | GK | Science</code>\n"
            "• <code>/tagall Sab log online aao!</code> (Admin Only)"
        )
        rows = [[{"text": "⬅️ ʙᴀᴄᴋ ᴛᴏ ʜᴇʟᴘ 3", "callback_data": "open_help3", "style": "primary"}]]
        await loop.run_in_executor(None, send_colored_telegram_msg, client.bot_token, cq.message.chat.id, txt, rows)
        await cq.answer()
    elif data == "open_owner_card":
        txt = (
            "👑 <b>「 ʀᴏʏᴀʟ ᴏᴡɴᴇʀ & ɴᴇᴛᴡᴏʀᴋ 」</b>\n"
            "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
            "🦁 <b>ᴏᴡɴᴇʀ :</b> ᥫ᭡ ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ❄️ (@THAKUR_YUVII)\n"
            "📢 <b>ᴜᴘᴅᴀᴛᴇs :</b> @u_p_d_a_ted\n"
            "💬 <b>sᴜᴘᴘᴏʀᴛ :</b> <a href='https://t.me/+2gBx8WQed8o3MTlk'>ᴊᴏɪɴ sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ</a>"
        )
        rows = [[{"text": "🗑️ ᴄʟᴏsᴇ", "callback_data": "close_help3", "style": "danger"}]]
        await loop.run_in_executor(None, send_colored_telegram_msg, client.bot_token, cq.message.chat.id, txt, rows)
        await cq.answer()

@Client.on_message(filters.command(["solve", "doubt"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def solve_cmd(client: Client, message: Message):
    q = message.text.split(None, 1)[1] if len(message.command) > 1 else (message.reply_to_message.text if message.reply_to_message else "")
    if not q:
        await message.reply_text("🧮 Sawal likhein ya kisi question par reply karein! Example:\n<code>/solve Find derivative of x^3 + 5x</code>")
        message.stop_propagation()
    st = await message.reply_text("🧠 <b>Step-by-step solution taiyaar ho raha hai...</b>")
    prompt = f"Solve this academic question step-by-step in simple Hindi/Hinglish with clear final answer and short trick if applicable:\n\n{q}"
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, gemini_premium_query, prompt, 1500)
    await st.delete()
    if res:
        res = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", res)
        await message.reply_text(f"✅ <b>「 sᴛᴇᴘ-ʙʏ-sᴛᴇᴘ sᴏʟᴜᴛɪᴏɴ 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{res[:3800]}")
    message.stop_propagation()

@Client.on_message(filters.command(["pyq", "pyqs"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def pyq_cmd(client: Client, message: Message):
    topic = message.text.split(None, 1)[1] if len(message.command) > 1 else "SSC CGL & CHSL General Awareness"
    st = await message.reply_text(f"📜 <b>{topic}</b> ke Previous Year Questions nikal rahe hain...")
    prompt = f"Give 10 real Previous Year Questions (PYQs) with exam year tag, correct answer, and short memory trick in Hindi/Hinglish for: '{topic}'."
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, gemini_premium_query, prompt, 1800)
    await st.delete()
    if res:
        res = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", res)
        await message.reply_text(f"📜 <b>「 ᴘʏǫ ʙᴀɴᴋ : {topic.upper()} 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{res[:3800]}")
    message.stop_propagation()

@Client.on_message(filters.command(["diff", "difference", "compare"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def diff_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("⚖️ Example: <code>/diff Mitosis vs Meiosis</code> ya <code>/diff Lok Sabha vs Rajya Sabha</code>")
        message.stop_propagation()
    topic = message.text.split(None, 1)[1]
    st = await message.reply_text(f"⚖️ <b>{topic}</b> ka comparison ban raha hai...")
    prompt = f"Explain the key differences between '{topic}' in 6-8 crisp point-by-point comparisons in Hinglish/Hindi for exam revision."
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, gemini_premium_query, prompt, 1500)
    await st.delete()
    if res:
        res = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", res)
        await message.reply_text(f"⚖️ <b>「 ᴅɪғғᴇʀᴇɴᴄᴇ : {topic.upper()} 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{res[:3800]}")
    message.stop_propagation()

@Client.on_message(filters.command(["vocab", "english"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def vocab_cmd(client: Client, message: Message):
    st = await message.reply_text("📖 <b>Aaj ke Top 5 Exam Vocabulary Words aa rahe hain...</b>")
    prompt = "Give 5 high-frequency SSC CGL/CHSL English vocabulary words with: 1) Hindi Meaning, 2) 2 Synonyms & 1 Antonym, 3) Funny Desi Memory Trick, 4) Example sentence."
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, gemini_premium_query, prompt, 1500)
    await st.delete()
    if res:
        res = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", res)
        await message.reply_text(f"📖 <b>「 ᴅᴀɪʟʏ s s c ᴠᴏᴄᴀʙ ʙᴏᴏsᴛᴇʀ 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{res[:3800]}")
    message.stop_propagation()

@Client.on_message(filters.command(["define", "meaning"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def define_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("📘 Example: <code>/define Osmosis</code> ya <code>/define Inflation</code>")
        message.stop_propagation()
    word = message.text.split(None, 1)[1]
    prompt = f"Define '{word}' clearly in simple Hindi + English with 1 real-life example in 4-5 lines."
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, gemini_premium_query, prompt, 600)
    if res:
        res = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", res)
        await message.reply_text(f"📘 <b>「 ᴅᴇғɪɴɪᴛɪᴏɴ : {word.upper()} 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{res}")
    message.stop_propagation()

@Client.on_message(filters.command(["essay", "letter", "article"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def essay_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("✍️ Example: <code>/essay Artificial Intelligence in Education</code>")
        message.stop_propagation()
    topic = message.text.split(None, 1)[1]
    st = await message.reply_text(f"✍️ <b>{topic}</b> par essay likha ja raha hai...")
    prompt = f"Write a well-structured, high-scoring 250-word essay/article on '{topic}' with Introduction, Main Body, and Conclusion."
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, gemini_premium_query, prompt, 1500)
    await st.delete()
    if res:
        res = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", res)
        await message.reply_text(f"✍️ <b>「 ᴇssᴀʏ : {topic.upper()} 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{res[:3800]}")
    message.stop_propagation()

@Client.on_message(filters.command(["poll", "vote"], prefixes=["/", "!"]) & filters.group, group=-1)
async def custom_poll_cmd(client: Client, message: Message):
    if "|" not in message.text:
        await message.reply_text("📊 Example:\n<code>/poll Aaj kaunsa subject padhein? | Chemistry | Physics | GK-GS</code>")
        message.stop_propagation()
    parts = [p.strip() for p in message.text.split(None, 1)[1].split("|") if p.strip()]
    if len(parts) < 3:
        await message.reply_text("❌ Kam se kam 1 question aur 2 options `|` lagakar likhein!")
        message.stop_propagation()
    await client.send_poll(message.chat.id, question=parts[0][:290], options=[o[:95] for o in parts[1:10]], is_anonymous=False)
    message.stop_propagation()

@Client.on_message(filters.command("afk", prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def set_afk_cmd(client: Client, message: Message):
    reason = message.text.split(None, 1)[1] if len(message.command) > 1 else "Padhai / Busy hoon"
    AFK_USERS[message.from_user.id] = reason
    await message.reply_text(f"💤 {message.from_user.mention} ab <b>AFK</b> hain!\n📝 <b>Reason :</b> <i>{reason}</i>")
    message.stop_propagation()

@Client.on_message(filters.group & ~filters.forwarded, group=3)
async def check_afk_mentions(client: Client, message: Message):
    if not message.from_user or message.from_user.is_bot:
        return
    uid = message.from_user.id
    if uid in AFK_USERS and not (message.text and message.text.lower().startswith(("/afk", "!afk"))):
        del AFK_USERS[uid]
        await message.reply_text(f"👋 Welcome back {message.from_user.mention}! Aapka <b>AFK</b> mode hata diya gaya hai.")
    if message.reply_to_message and message.reply_to_message.from_user:
        target = message.reply_to_message.from_user
        if target.id in AFK_USERS and target.id != uid:
            await message.reply_text(f"💤 <b>{target.first_name}</b> abhi AFK hain!\n📝 <b>Reason :</b> <i>{AFK_USERS[target.id]}</i>")


@Client.on_callback_query(filters.regex("^coming_soon_btn$"))
async def coming_soon_alert(client: Client, cq: CallbackQuery):
    await cq.answer("🚀 ɴᴇᴡ ᴜʟᴛʀᴀ ғᴇᴀᴛᴜʀᴇs ᴄᴏᴍɪɴɢ sᴏᴏɴ! ꜱᴛᴀʏ ᴛᴜɴᴇᴅ ᴡɪᴛʜ @THAKUR_YUVII 👑", show_alert=True)
