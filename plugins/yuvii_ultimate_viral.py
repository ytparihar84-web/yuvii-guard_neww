import os
import re
import ssl
import json
import time
import asyncio
import urllib.request
import urllib.parse
from pyrogram import Client, filters, enums
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

API_KEY = "AQ.Ab8RN6JeowBKuSlWz77fcJpKINPZug_b8dlI3B8JmWHi3csVDQ"
NOTES_FILE = "yuvii_group_notes.json"
FILTERS_FILE = "yuvii_group_filters.json"

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

def load_json(path):
    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

async def is_admin(client: Client, chat_id: int, user_id: int) -> bool:
    if user_id == 8790453568:
        return True
    try:
        m = await client.get_chat_member(chat_id, user_id)
        return m.status in [enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.OWNER]
    except Exception:
        return False

def gemini_search_query(prompt: str, max_tokens: int = 1200):
    body = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": f"Current Year: 2026.\n{prompt}"}]}],
        "tools": [{"google_search": {}}],
        "generationConfig": {"temperature": 0.5, "maxOutputTokens": max_tokens}
    }).encode("utf-8")
    headers = {"Content-Type": "application/json", "x-goog-api-key": API_KEY.strip()}
    for model in ["gemini-2.5-flash", "gemini-2.0-flash"]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            req = urllib.request.Request(url, data=body, headers=headers)
            with urllib.request.urlopen(req, timeout=15, context=CTX) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception:
            continue
    return None

def get_help5_text():
    return (
        "🌟 <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ • ᴠɪʀᴀʟ & ᴛʀᴇɴᴅɪɴɢ sᴜɪᴛᴇ (ʜᴇʟᴘ 5) 」</b> 👑\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"

        "📌 <b>1. ʀᴏsᴇ-sᴛʏʟᴇ ɴᴏᴛᴇs & ᴀᴜᴛᴏ-ғɪʟᴛᴇʀs :</b>\n\n"
        "  • <code>/save [ɴᴀᴍᴇ]</code> (ʀᴇᴘʟʏ) • <code>#ɴᴀᴍᴇ</code> • <code>/saved</code>\n"
        "    ╰ <i>sᴀᴠᴇ ᴄᴜsᴛᴏᴍ ɢʀᴏᴜᴘ ɴᴏᴛᴇs & ɪɴsᴛᴀɴᴛ ʜᴀsʜᴛᴀɢ ᴛʀɪɢɢᴇʀ</i>\n\n"
        "  • <code>/filter [ᴡᴏʀᴅ]</code> (ʀᴇᴘʟʏ) • <code>/stopfilter [ᴡᴏʀᴅ]</code>\n"
        "    ╰ <i>ᴀᴜᴛᴏ-ʀᴇᴘʟʏ ᴏɴ ᴀɴʏ ᴋᴇʏᴡᴏʀᴅ ɪɴ ɢʀᴏᴜᴘ</i>\n\n"

        "🎬 <b>2. ᴇɴᴛᴇʀᴛᴀɪɴᴍᴇɴᴛ, ᴍᴏᴠɪᴇs & ᴀɴɪᴍᴇ :</b>\n\n"
        "  • <code>/movie [ɴᴀᴍᴇ]</code> • <code>/lyrics [sᴏɴɢ]</code>\n"
        "    ╰ <i>ɪᴍᴅʙ ʀᴀᴛɪɴɢ, ᴄᴀsᴛ, ᴏᴛᴛ & ғᴜʟʟ sᴏɴɢ ʟʏʀɪᴄs</i>\n\n"
        "  • <code>/anime</code> • <code>/waifu</code> • <code>/imagine [ᴘʀᴏᴍᴘᴛ]</code>\n"
        "    ╰ <i>ʜᴅ ᴀɴɪᴍᴇ ᴀʀᴛᴡᴏʀᴋ & ᴀɪ ɪᴍᴀɢᴇ ɢᴇɴᴇʀᴀᴛᴏʀ</i>\n\n"

        "💹 <b>3. ᴄʟᴏᴜᴅ ʟɪɴᴋ, ᴄʀʏᴘᴛᴏ & ᴅᴜᴀʟ ᴠᴏɪᴄᴇ :</b>\n\n"
        "  • <code>/tgm</code> (ʀᴇᴘʟʏ ᴛᴏ ᴘʜᴏᴛᴏ)\n"
        "    ╰ <i>ᴄᴏɴᴠᴇʀᴛ ᴀɴʏ ᴘʜᴏᴛᴏ ɪɴᴛᴏ ᴘᴇʀᴍᴀɴᴇɴᴛ ᴡᴇʙ ᴜʀʟ</i>\n\n"
        "  • <code>/crypto [ʙᴛᴄ/ᴛᴏɴ/ᴇᴛʜ]</code>\n"
        "    ╰ <i>ʟɪᴠᴇ ɪɴʀ (₹) & ᴜsᴅ ($) ᴄʀʏᴘᴛᴏ ᴍᴀʀᴋᴇᴛ ᴛʀᴀᴄᴋᴇʀ</i>\n\n"
        "  • <code>/tts_en [ᴛᴇxᴛ]</code> • <code>/tts_hi [ᴛᴇxᴛ]</code>\n"
        "    ╰ <i>ᴇɴɢʟɪsʜ & ʜɪɴᴅɪ ᴀɪ ᴠᴏɪᴄᴇ ɴᴏᴛᴇ ɢᴇɴᴇʀᴀᴛᴏʀ</i>\n\n"

        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
        "👑 <i>ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ᴏs • ᴛʀᴇɴᴅɪɴɢ ᴇᴅɪᴛɪᴏɴ</i>"
    )

def get_help5_kb():
    from plugins.yuvii_pro_suite import make_btn
    return InlineKeyboardMarkup([
        [
            make_btn("🛠️ ʜᴇʟᴘ 4 • ᴘᴏᴡᴇʀ ᴘᴀᴄᴋ", callback_data="open_help4_inline", color="primary"),
            make_btn("🎓 ʜᴇʟᴘ 3 • sᴛᴜᴅʏ & ᴀɪ", callback_data="open_help3_inline", color="success")
        ],
        [
            make_btn("⬅️ ʙᴀᴄᴋ ᴛᴏ ʜᴏᴍᴇ", callback_data="back_to_clean_home", color="primary"),
            make_btn("🗑️ ᴄʟᴏsᴇ", callback_data="close_help3", color="danger")
        ]
    ])

@Client.on_message(filters.command(["help5", "viral", "trending"], prefixes=["/", "!"]) & ~filters.forwarded, group=-10)
async def help5_cmd(client: Client, message: Message):
    await message.reply_text(get_help5_text(), reply_markup=get_help5_kb(), disable_web_page_preview=True)
    message.stop_propagation()

@Client.on_callback_query(filters.regex("^open_help5_inline$"), group=-10)
async def help5_inline_cb(client: Client, cq: CallbackQuery):
    await cq.message.edit_text(get_help5_text(), reply_markup=get_help5_kb(), disable_web_page_preview=True)
    await cq.answer("🌟 ʜᴇʟᴘ 5 • ᴠɪʀᴀʟ & ᴛʀᴇɴᴅɪɴɢ")

# ==========================================
# 1. /tgm — Photo to Permanent Public Web URL
# ==========================================
@Client.on_message(filters.command(["tgm", "telegraph", "imgurl"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def photo_to_url_cmd(client: Client, message: Message):
    rep = message.reply_to_message
    if not rep or not rep.photo:
        await message.reply_text("🖼️ Kisi photo par reply karke <code>/tgm</code> likhein!")
        message.stop_propagation()
    st = await message.reply_text("☁️ <b>ᴜᴘʟᴏᴀᴅɪɴɢ ᴘʜᴏᴛᴏ ᴛᴏ ᴄʟᴏᴜᴅ...</b>")
    os.makedirs("downloads", exist_ok=True)
    path = await rep.download(file_name=f"downloads/up_{message.from_user.id}.jpg")
    try:
        import subprocess
        out = subprocess.check_output(["curl", "-s", "-F", "reqtype=fileupload", "-F", f"fileToUpload=@{path}", "https://catbox.moe/user/api.php"], timeout=20).decode("utf-8").strip()
        if out.startswith("http"):
            await st.edit_text(
                f"☁️ <b>「 ʏᴜᴠɪɪ ᴄʟᴏᴜᴅ ɪᴍᴀɢᴇ ᴜʀʟ 」</b>\n"
                f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
                f"🔗 <b>ᴘᴇʀᴍᴀɴᴇɴᴛ ʟɪɴᴋ :</b>\n<code>{out}</code>",
                disable_web_page_preview=True
            )
        else:
            await st.edit_text("❌ Upload failed, dobara try karein.")
    except Exception as e:
        await st.edit_text(f"❌ Error: <code>{e}</code>")
    finally:
        if os.path.exists(path):
            os.remove(path)
    message.stop_propagation()

# ==========================================
# 2. ROSE-STYLE NOTES: /save, #notename, /saved, /clearnote
# ==========================================
@Client.on_message(filters.command(["save", "savenote"], prefixes=["/", "!"]) & filters.group, group=-4)
async def save_note_cmd(client: Client, message: Message):
    if not await is_admin(client, message.chat.id, message.from_user.id):
        await message.reply_text("❌ Sirf Admins hi notes save kar sakte hain!")
        message.stop_propagation()
    if len(message.command) < 2 or not message.reply_to_message:
        await message.reply_text("📌 Kisi message par reply karke likhein: <code>/save rules</code>")
        message.stop_propagation()
    note_name = re.sub(r"[^a-zA-Z0-9_]", "", message.command[1].lower())
    content = message.reply_to_message.text or message.reply_to_message.caption or ""
    if not content:
        await message.reply_text("❌ Sirf text ya caption wale message ko note bana sakte hain!")
        message.stop_propagation()
    data = load_json(NOTES_FILE)
    cid = str(message.chat.id)
    data.setdefault(cid, {})[note_name] = content
    save_json(NOTES_FILE, data)
    await message.reply_text(f"✅ Note <code>#{note_name}</code> save ho gaya! Ab group me koi bhi <code>#{note_name}</code> likhega toh ye note aayega.")
    message.stop_propagation()

@Client.on_message(filters.command(["saved", "allnotes"], prefixes=["/", "!"]) & filters.group, group=-4)
async def list_notes_cmd(client: Client, message: Message):
    data = load_json(NOTES_FILE).get(str(message.chat.id), {})
    if not data:
        await message.reply_text("📭 Is group me abhi koi saved note nahi hai.")
        message.stop_propagation()
    items = "\n".join(f"• <code>#{k}</code>" for k in sorted(data.keys()))
    await message.reply_text(f"📌 <b>「 sᴀᴠᴇᴅ ɢʀᴏᴜᴘ ɴᴏᴛᴇs 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{items}")
    message.stop_propagation()

@Client.on_message(filters.command(["clearnote", "delnote"], prefixes=["/", "!"]) & filters.group, group=-4)
async def clear_note_cmd(client: Client, message: Message):
    if not await is_admin(client, message.chat.id, message.from_user.id) or len(message.command) < 2:
        return
    name = message.command[1].lower().lstrip("#")
    data = load_json(NOTES_FILE)
    cid = str(message.chat.id)
    if name in data.get(cid, {}):
        del data[cid][name]
        save_json(NOTES_FILE, data)
        await message.reply_text(f"🗑️ Note <code>#{name}</code> delete kar diya gaya!")
    message.stop_propagation()

# ==========================================
# 3. AUTO-FILTERS: /filter, /stopfilter
# ==========================================
@Client.on_message(filters.command(["filter", "addfilter"], prefixes=["/", "!"]) & filters.group, group=-4)
async def add_filter_cmd(client: Client, message: Message):
    if not await is_admin(client, message.chat.id, message.from_user.id):
        await message.reply_text("❌ Sirf Admins hi filter laga sakte hain!")
        message.stop_propagation()
    if len(message.command) < 2 or not message.reply_to_message:
        await message.reply_text("⚙️ Kisi reply message par likhein: <code>/filter welcome</code>")
        message.stop_propagation()
    kw = message.command[1].lower()
    reply_txt = message.reply_to_message.text or message.reply_to_message.caption or ""
    if not reply_txt:
        return
    data = load_json(FILTERS_FILE)
    data.setdefault(str(message.chat.id), {})[kw] = reply_txt
    save_json(FILTERS_FILE, data)
    await message.reply_text(f"✅ Filter <code>{kw}</code> active ho gaya!")
    message.stop_propagation()

@Client.on_message(filters.command(["stopfilter", "delfilter"], prefixes=["/", "!"]) & filters.group, group=-4)
async def del_filter_cmd(client: Client, message: Message):
    if not await is_admin(client, message.chat.id, message.from_user.id) or len(message.command) < 2:
        return
    kw = message.command[1].lower()
    data = load_json(FILTERS_FILE)
    cid = str(message.chat.id)
    if kw in data.get(cid, {}):
        del data[cid][kw]
        save_json(FILTERS_FILE, data)
        await message.reply_text(f"🗑️ Filter <code>{kw}</code> hata diya gaya!")
    message.stop_propagation()

@Client.on_message(filters.group & filters.text & ~filters.forwarded, group=4)
async def trigger_notes_and_filters(client: Client, message: Message):
    if not message.text or message.text.startswith(("/", "!")):
        return
    cid = str(message.chat.id)
    txt = message.text.strip()
    if txt.startswith("#") and len(txt) > 1:
        n_key = txt[1:].split()[0].lower()
        notes = load_json(NOTES_FILE).get(cid, {})
        if n_key in notes:
            await message.reply_text(notes[n_key], disable_web_page_preview=True)
            return
    filters_map = load_json(FILTERS_FILE).get(cid, {})
    low = txt.lower()
    for kw, ans in filters_map.items():
        if re.search(rf"\b{re.escape(kw)}\b", low):
            await message.reply_text(ans, disable_web_page_preview=True)
            break

# ==========================================
# 4. /movie [name] & /lyrics [song]
# ==========================================
@Client.on_message(filters.command(["movie", "imdb", "series"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def movie_info_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🎬 Example: <code>/movie KGF Chapter 2</code> ya <code>/movie Mirzapur</code>")
        message.stop_propagation()
    q = message.text.split(None, 1)[1]
    st = await message.reply_text(f"🎬 <b>{q}</b> ki IMDb & OTT details nikal rahe hain...")
    prompt = f"Give Movie/Series details for '{q}' in clean Hinglish bullet points: Title & Year, IMDb Rating, Genre, Director & Main Cast, OTT Platform in India, and 3-line Story Summary."
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, gemini_search_query, prompt, 900)
    await st.delete()
    if res:
        res = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", res)
        await message.reply_text(f"🎬 <b>「 ᴍᴏᴠɪᴇ ɪɴᴛᴇʟ : {q.upper()} 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{res[:3600]}")
    message.stop_propagation()

@Client.on_message(filters.command(["lyrics", "lyric"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def lyrics_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🎵 Example: <code>/lyrics Tu Jo Mila Bajrangi Bhaijaan</code>")
        message.stop_propagation()
    song = message.text.split(None, 1)[1]
    st = await message.reply_text(f"🎵 <b>{song}</b> ke lyrics khoj rahe hain...")
    prompt = f"Provide the accurate song lyrics for '{song}' with Singer & Movie/Album name at top."
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, gemini_search_query, prompt, 1500)
    await st.delete()
    if res:
        res = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", res)
        await message.reply_text(f"🎵 <b>「 ʟʏʀɪᴄs : {song.upper()} 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{res[:3800]}")
    message.stop_propagation()

# ==========================================
# 5. /anime or /waifu — HD Anime Artwork
# ==========================================
@Client.on_message(filters.command(["anime", "waifu", "neko"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def anime_art_cmd(client: Client, message: Message):
    try:
        req = urllib.request.Request("https://api.waifu.pics/sfw/waifu", headers={"User-Agent": "Mozilla/5.0"})
        loop = asyncio.get_event_loop()
        raw = await loop.run_in_executor(None, lambda: urllib.request.urlopen(req, timeout=8, context=CTX).read().decode("utf-8"))
        img_url = json.loads(raw)["url"]
        await message.reply_photo(img_url, caption="✨ <b>「 ʏᴜᴠɪɪ ᴀɴɪᴍᴇ ɢᴀʟʟᴇʀʏ 」</b>")
    except Exception:
        await message.reply_text("❌ Anime server abhi busy hai, thodi der baad try karein!")
    message.stop_propagation()

# ==========================================
# 6. /crypto [coin] — Live INR & USD Price
# ==========================================
@Client.on_message(filters.command(["crypto", "coin", "price"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def crypto_price_cmd(client: Client, message: Message):
    coin_map = {"btc": "bitcoin", "eth": "ethereum", "ton": "the-open-network", "sol": "solana", "doge": "dogecoin", "bnb": "binancecoin"}
    raw_c = message.command[1].lower() if len(message.command) > 1 else "bitcoin"
    cid = coin_map.get(raw_c, raw_c)
    try:
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={urllib.parse.quote(cid)}&vs_currencies=inr,usd&include_24hr_change=true"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        loop = asyncio.get_event_loop()
        raw = await loop.run_in_executor(None, lambda: urllib.request.urlopen(req, timeout=8, context=CTX).read().decode("utf-8"))
        d = json.loads(raw).get(cid)
        if not d:
            await message.reply_text("❌ Coin nahi mila! Example: <code>/crypto btc</code>, <code>/crypto ton</code>, <code>/crypto sol</code>")
            message.stop_propagation()
        chg = round(d.get("inr_24h_change", 0), 2)
        arrow = "📈" if chg >= 0 else "📉"
        await message.reply_text(
            f"💹 <b>「 ʟɪᴠᴇ ᴄʀʏᴘᴛᴏ : {cid.upper()} 」</b>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🇮🇳 <b>ɪɴʀ ᴘʀɪᴄᴇ :</b> <code>₹{d['inr']:,}</code>\n"
            f"🇺🇸 <b>ᴜsᴅ ᴘʀɪᴄᴇ :</b> <code>${d['usd']:,}</code>\n"
            f"{arrow} <b>24ʜ ᴄʜᴀɴɢᴇ :</b> <code>{chg}%</code>"
        )
    except Exception as e:
        await message.reply_text(f"❌ Crypto API error: <code>{e}</code>")
    message.stop_propagation()

# ==========================================
# 7. /tts_en & /tts_hi — English & Hindi Voice Generator
# ==========================================
@Client.on_message(filters.command(["tts_en", "tts_hi"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def dual_tts_cmd(client: Client, message: Message):
    lang = "en" if message.command[0].lower() == "tts_en" else "hi"
    txt = message.text.split(None, 1)[1] if len(message.command) > 1 else (message.reply_to_message.text if message.reply_to_message else "")
    if not txt:
        await message.reply_text(f"🎙️ Example: <code>/{message.command[0].lower()} Hello Yuvii Boss!</code>")
        message.stop_propagation()
    os.makedirs("downloads", exist_ok=True)
    mp3 = f"downloads/v_{lang}_{message.from_user.id}.mp3"
    tts_url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={urllib.parse.quote(txt[:200])}&tl={lang}&client=tw-ob"
    req = urllib.request.Request(tts_url, headers={"User-Agent": "Mozilla/5.0"})
    loop = asyncio.get_event_loop()
    def save_v():
        with urllib.request.urlopen(req, timeout=8, context=CTX) as r, open(mp3, "wb") as f:
            f.write(r.read())
    await loop.run_in_executor(None, save_v)
    await message.reply_voice(mp3, caption=f"🎙️ <b>({lang.upper()})</b> <i>{txt[:80]}</i>")
    if os.path.exists(mp3):
        os.remove(mp3)
    message.stop_propagation()
