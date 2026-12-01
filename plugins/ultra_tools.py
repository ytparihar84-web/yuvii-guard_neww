import os
import re
import ssl
import json
import random
import asyncio
import urllib.request
import urllib.parse
from pyrogram import Client, filters, enums
from pyrogram.types import Message

API_KEY = "AQ.Ab8RN6JeowBKuSlWz77fcJpKINPZug_b8dlI3B8JmWHi3csVDQ"
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

def gemini_live_query(prompt, use_search=True, max_tokens=600):
    body = {
        "contents": [{"role": "user", "parts": [{"text": f"Current Year: 2026.\n{prompt}"}]}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": max_tokens}
    }
    if use_search:
        body["tools"] = [{"google_search": {}}]

    payload = json.dumps(body).encode("utf-8")
    headers = {"Content-Type": "application/json", "x-goog-api-key": API_KEY.strip()}

    for model in ["gemini-2.5-flash", "gemini-2.0-flash"]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            req = urllib.request.Request(url, data=payload, headers=headers)
            with urllib.request.urlopen(req, timeout=15, context=CTX) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except:
            continue
    return None

# 1. Live News & Current Affairs (/news [topic])
@Client.on_message(filters.command(["news", "taaza", "current"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def live_news_cmd(client: Client, message: Message):
    topic = message.text.split(None, 1)[1] if len(message.command) > 1 else "India & World Top Breaking News Today"
    st = await message.reply_text(f"📰 <b>{topic}</b> ki live news nikal rahe hain...")
    prompt = f"Give top 6 latest real-time news headlines for '{topic}' in crisp Hinglish/Hindi bullet points with brief 1-line details."
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, gemini_live_query, prompt, True, 800)
    await st.delete()
    if res:
        res = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", res)
        await message.reply_text(f"📰 <b>「 ʟɪᴠᴇ ɴᴇᴡs : {topic.upper()} 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{res}", disable_web_page_preview=True)
    else:
        await message.reply_text("❌ Abhi live news fetch nahi ho payi, thodi der baad try karein.")
    message.stop_propagation()

# 2. Live Weather (/weather [city])
@Client.on_message(filters.command(["weather", "mausam"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def weather_cmd(client: Client, message: Message):
    city = message.text.split(None, 1)[1] if len(message.command) > 1 else "New Delhi"
    st = await message.reply_text(f"🌦️ <b>{city}</b> ka live mausam check ho raha hai...")
    try:
        url = f"https://wttr.in/{urllib.parse.quote(city)}?format=j1"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        loop = asyncio.get_event_loop()
        raw = await loop.run_in_executor(None, lambda: urllib.request.urlopen(req, timeout=8, context=CTX).read().decode("utf-8"))
        w = json.loads(raw)["current_condition"][0]
        temp = w["temp_C"]
        feels = w["FeelsLikeC"]
        hum = w["humidity"]
        wind = w["windspeedKmph"]
        desc = w["weatherDesc"][0]["value"]
        await st.edit_text(
            f"🌦️ <b>「 ʟɪᴠᴇ ᴡᴇᴀᴛʜᴇʀ : {city.upper()} 」</b>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🌡️ <b>ᴛᴇᴍᴘᴇʀᴀᴛᴜʀᴇ :</b> <code>{temp}°C</code> (Feels like <code>{feels}°C</code>)\n"
            f"☁️ <b>ᴄᴏɴᴅɪᴛɪᴏɴ :</b> {desc}\n"
            f"💧 <b>ʜᴜᴍɪᴅɪᴛʏ :</b> <code>{hum}%</code>\n"
            f"💨 <b>ᴡɪɴᴅ sᴘᴇᴇᴅ :</b> <code>{wind} km/h</code>"
        )
    except:
        await st.edit_text("❌ City ka mausam nahi mila, sahi spelling likh kar try karein!")
    message.stop_propagation()

# 3. Instant Translator (/tr [lang] [text])
@Client.on_message(filters.command(["tr", "translate"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def translate_cmd(client: Client, message: Message):
    if len(message.command) < 2 and not message.reply_to_message:
        await message.reply_text("🌐 Example: <code>/tr hi How are you?</code> ya kisi message par reply karke <code>/tr en</code> likhein.")
        message.stop_propagation()
    target_lang = message.command[1] if len(message.command) > 1 else "Hindi"
    if len(message.command) > 2:
        text_to_tr = message.text.split(None, 2)[2]
    elif message.reply_to_message:
        text_to_tr = message.reply_to_message.text or message.reply_to_message.caption or ""
    else:
        text_to_tr = message.command[1]
        target_lang = "Hindi"

    prompt = f"Translate the following text into {target_lang}. Give ONLY the translated text without extra explanation:\n\n{text_to_tr}"
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, gemini_live_query, prompt, False, 400)
    if res:
        await message.reply_text(f"🌐 <b>ᴛʀᴀɴsʟᴀᴛɪᴏɴ ({target_lang}) :</b>\n\n{res}")
    message.stop_propagation()

# 4. Smart Calculator (/calc [expression])
@Client.on_message(filters.command(["calc", "math"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def calc_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🧮 Example: <code>/calc (450 * 18) / 100</code>")
        message.stop_propagation()
    expr = message.text.split(None, 1)[1].replace("×", "*").replace("÷", "/").replace("^", "**")
    if not re.match(r"^[0-9+\-*/().%\s]+$", expr):
        await message.reply_text("❌ Sirf numbers aur math symbols (+, -, *, /, %) likhein!")
        message.stop_propagation()
    try:
        ans = eval(expr, {"__builtins__": None}, {})
        await message.reply_text(f"🧮 <b>ᴇxᴘʀᴇssɪᴏɴ :</b> <code>{expr}</code>\n✅ <b>ʀᴇsᴜʟᴛ :</b> <code>{ans}</code>")
    except:
        await message.reply_text("❌ Galat math expression hai!")
    message.stop_propagation()

# 5. QR Code Generator (/qr [text/link])
@Client.on_message(filters.command(["qr", "qrcode"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def qr_cmd(client: Client, message: Message):
    data_txt = message.text.split(None, 1)[1] if len(message.command) > 1 else (message.reply_to_message.text if message.reply_to_message else "")
    if not data_txt:
        await message.reply_text("📱 Example: <code>/qr https://t.me/THAKUR_YUVII</code>")
        message.stop_propagation()
    os.makedirs("downloads", exist_ok=True)
    qr_path = f"downloads/qr_{message.from_user.id}.png"
    qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=500x500&data={urllib.parse.quote(data_txt)}"
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, lambda: urllib.request.urlretrieve(qr_url, qr_path))
    await message.reply_photo(qr_path, caption=f"📱 <b>ʏᴜᴠɪɪ ǫʀ ɢᴇɴᴇʀᴀᴛᴏʀ</b>\n🔗 <code>{data_txt[:100]}</code>")
    if os.path.exists(qr_path):
        os.remove(qr_path)
    message.stop_propagation()

# 6. Savage Hinglish Roast (/roast [reply])
@Client.on_message(filters.command(["roast", "beizzati"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def roast_cmd(client: Client, message: Message):
    target = message.reply_to_message.from_user if (message.reply_to_message and message.reply_to_message.from_user) else message.from_user
    if target.id == 8790453568:
        await message.reply_text("👑 <b>Yuvii Thakur</b> mere Boss hain, unko roast karne ki himmat kisi me nahi! 🔥")
        message.stop_propagation()
    roasts = [
        f"🔥 {target.mention}, teri shakal dekh kar toh mobile ka front camera bhi hang ho jata hai! 😂",
        f"⚡ {target.mention}, itna dimaag mat laga bhai — jo cheez hai hi nahi uspe load nahi daalte! 🤣",
        f"💀 {target.mention}, tu group me aata hai toh silence bhi bolta hai — 'bhai tu rehne de'! 😎",
        f"🚀 {target.mention}, teri baaton me utna hi logic hai jitna bina sim ke phone me network! 😂"
    ]
    await message.reply_text(random.choice(roasts))
    message.stop_propagation()

# 7. Royal Quotes (/quote)
@Client.on_message(filters.command(["quote", "shayari", "attitude"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def royal_quote_cmd(client: Client, message: Message):
    quotes = [
        "👑 <i>Hum wahan khade hote hain jahan matter bade hote hain — naam hi kaafi hai!</i> 🔥",
        "⚡ <i>Waqt sabka aata hai, bas hamara daur chal raha hai!</i> 🦁",
        "💎 <i>Shauk toh hamare bhi nawabi hain, bas dikhawa karna aadat nahi!</i> ✨",
        "🚀 <i>Jalne wale jalte rahenge, hum apni raftaar se aage badhte rahenge!</i> 🔥"
    ]
    await message.reply_text(f"✨ <b>「 ʀᴏʏᴀʟ ǫᴜᴏᴛᴇ 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{random.choice(quotes)}")
    message.stop_propagation()

# 8. Animated Telegram Mini-Games (/dice, /dart, /football, /basketball, /slot)
@Client.on_message(filters.command(["dice", "dart", "football", "basketball", "slot"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def emoji_games_cmd(client: Client, message: Message):
    cmd = message.command[0].lower()
    emoji_map = {"dice": "🎲", "dart": "🎯", "football": "⚽", "basketball": "🏀", "slot": "🎰"}
    await client.send_dice(message.chat.id, emoji=emoji_map[cmd])
    message.stop_propagation()

# 9. Master All-Commands Menu (/allhelp)
@Client.on_message(filters.command(["allhelp", "features", "menu"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def all_features_menu(client: Client, message: Message):
    await message.reply_text(
        "👑 <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ᴜʟᴛʀᴀ ᴠɪᴘ • ᴀʟʟ ғᴇᴀᴛᴜʀᴇs 」</b> 👑\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        "🎵 <b>ᴍᴜsɪᴄ & ᴠɪᴅᴇᴏ ᴠᴄ :</b>\n"
        "• <code>/yplay</code> • <code>/vplay</code> • <code>/dl</code> • <code>/ytmp4</code>\n"
        "• Admin VC: <code>/skip</code> • <code>/stop</code> • <code>/pause</code> • <code>/resume</code>\n\n"
        "🎓 <b>sᴛᴜᴅʏ & ᴇxᴀᴍ sᴜɪᴛᴇ :</b>\n"
        "• <code>/cquiz [topic] [1-50]</code> • <code>/notes</code> • <code>/ytsum</code>\n"
        "• <code>/gk</code> • <code>/formula</code> • <code>/flash</code> • <code>/timer</code> • <code>/studyhelp</code>\n\n"
        "🤖 <b>ʟɪᴠᴇ ɢᴏᴏɢʟᴇ-ɢʀᴏᴜɴᴅᴇᴅ ᴀɪ :</b>\n"
        "• <code>/ask</code> • <code>/ai</code> • <code>/news</code> • <code>/weather</code> • <code>/tr</code>\n\n"
        "🛡️ <b>ᴀᴅᴍɪɴ & ɢʀᴏᴜᴘ ɢᴜᴀʀᴅ :</b>\n"
        "• <code>/tagall</code> • <code>/stoptag</code> • <code>/ban</code> • <code>/mute</code> • <code>/purge</code>\n\n"
        "🎮 <b>ғᴜɴ, ʟᴏᴠᴇ & ᴛᴏᴏʟs :</b>\n"
        "• <code>/love</code> • <code>/marry</code> • <code>/couples</code> • <code>/roast</code> • <code>/quote</code>\n"
        "• <code>/qr</code> • <code>/calc</code> • <code>/dice</code> • <code>/dart</code> • <code>/slot</code> • <code>/owner</code>\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>"
    )
    message.stop_propagation()
