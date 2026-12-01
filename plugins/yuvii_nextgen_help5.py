import os
import re
import ssl
import json
import asyncio
import urllib.request
import urllib.parse
from pyrogram import Client, filters
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup

API_KEY = "AQ.Ab8RN6JeowBKuSlWz77fcJpKINPZug_b8dlI3B8JmWHi3csVDQ"
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

def gemini_pro_task(prompt: str, use_search: bool = True, max_tokens: int = 2500):
    body = {
        "contents": [{"role": "user", "parts": [{"text": f"Current Year: 2026.\n{prompt}"}]}],
        "generationConfig": {"temperature": 0.6, "maxOutputTokens": max_tokens}
    }
    if use_search:
        body["tools"] = [{"google_search": {}}]
    payload = json.dumps(body).encode("utf-8")
    headers = {"Content-Type": "application/json", "x-goog-api-key": API_KEY.strip()}
    for model in ["gemini-2.5-flash", "gemini-2.0-flash"]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            req = urllib.request.Request(url, data=payload, headers=headers)
            with urllib.request.urlopen(req, timeout=25, context=CTX) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception:
            continue
    return None

def get_help5_text():
    return (
        "🚀 <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ • ɴᴇxᴛ-ɢᴇɴ ᴀɪ & ᴀʀᴄᴀᴅᴇ (ʜᴇʟᴘ 5) 」</b> 👑\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        "🎮 <b>1. ʟɪᴠᴇ ɪɴᴛᴇʀᴀᴄᴛɪᴠᴇ ɢᴀᴍᴇs & ᴀʀᴄᴀᴅᴇ :</b>\n\n"
        "  • <code>/mafia</code> • <code>/ttt</code> • <code>/mines [ʙᴇᴛ]</code>\n"
        "    ╰ <i>ᴍᴜʟᴛɪᴘʟᴀʏᴇʀ ᴍᴀғɪᴀ, ᴛɪᴄ-ᴛᴀᴄ-ᴛᴏᴇ & 5x5 ᴅɪᴀᴍᴏɴᴅ ᴍɪɴᴇs</i>\n\n"
        "  • <code>/arcade</code> • <code>/trivia</code> • <code>/wordle</code>\n"
        "    ╰ <i>3ᴅ ɴᴇᴏɴ ᴠɪᴘᴇʀ ᴀᴘᴘ, ғᴀsᴛᴇsᴛ ᴋʙᴄ & ᴡᴏʀᴅʟᴇ</i>\n\n"
        "  • <code>/duel [ᴄᴏɪɴs]</code> • <code>/rob</code> • <code>/daily</code> • <code>/rich</code>\n"
        "    ╰ <i>1ᴠ1 ᴀʀᴇɴᴀ ʙᴀᴛᴛʟᴇ, ᴠᴀᴜʟᴛ ʜᴇɪsᴛ & ᴛᴏᴘ 10 ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ</i>\n\n"
        "🖼️ <b>2. ʜᴅ ᴠɪsᴜᴀʟ ᴄᴀʀᴅs, sᴛɪᴄᴋᴇʀs & sᴛᴜᴅɪᴏ :</b>\n\n"
        "  • <code>/q</code> (ʀᴇᴘʟʏ) • <code>/profile</code> • <code>/ship</code> (ʀᴇᴘʟʏ)\n"
        "    ╰ <i>ǫᴜᴏᴛʟʏ sᴛɪᴄᴋᴇʀ, ᴄʏʙᴇʀ ɪᴅ ᴄᴀʀᴅ & ʟᴏᴠᴇ ᴍᴇᴛᴇʀ</i>\n\n"
        "  • <code>/wanted</code> • <code>/jail</code> • <code>/meme [ᴛᴏᴘ | ʙᴏᴛ]</code>\n"
        "    ╰ <i>ʙᴏᴜɴᴛʏ ᴘᴏsᴛᴇʀ, ᴊᴀɪʟ ᴏᴠᴇʀʟᴀʏ & ʜᴅ ᴍᴇᴍᴇ ᴍᴀᴋᴇʀ</i>\n\n"
        "  • <code>/vnote</code> • <code>/bass</code> • <code>/slowed</code> • <code>/8d</code> • <code>/robot</code>\n"
        "    ╰ <i>ʀᴏᴜɴᴅ ᴠɪᴅᴇᴏ ɴᴏᴛᴇ, sᴛᴜᴅɪᴏ ʀᴇᴍɪx & ᴠᴏɪᴄᴇ ᴄʜᴀɴɢᴇʀ</i>\n\n"
        "💻 <b>3. ᴀɪ ᴀᴘᴘ ʙᴜɪʟᴅᴇʀ, ʏᴛ-ᴅʟ & ᴡᴇʙ ɪɴᴛᴇʟ :</b>\n\n"
        "  • <code>/webgen [ɪᴅᴇᴀ]</code> • <code>/podcast [ᴛᴏᴘɪᴄ]</code> • <code>/aiimg</code>\n"
        "    ╰ <i>ʜᴛᴍʟ5 ᴀᴘᴘ ʙᴜɪʟᴅᴇʀ, ᴀᴜᴅɪᴏ ᴘᴏᴅᴄᴀsᴛ & 4-sᴛʏʟᴇ ᴀɪ ᴀʀᴛ</i>\n\n"
        "  • <code>/ytdl [sᴏɴɢ/ʟɪɴᴋ]</code> • <code>/movie</code> • <code>/lyrics</code> • <code>/crypto</code>\n"
        "    ╰ <i>ᴍᴘ3/ᴍᴘ4 ᴅᴏᴡɴʟᴏᴀᴅᴇʀ, ɪᴍᴅʙ, ʟʏʀɪᴄs & ʟɪᴠᴇ ᴄʀʏᴘᴛᴏ</i>\n\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
        "👑 <i>ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ᴏs • ɴᴇxᴛ-ɢᴇɴ ᴇᴅɪᴛɪᴏɴ</i>"
    )

def get_help5_kb():
    from plugins.yuvii_pro_suite import make_btn
    return InlineKeyboardMarkup([
        [
            make_btn("🎓 ʜᴇʟᴘ 3 • sᴛᴜᴅʏ", callback_data="open_help3_inline", color="success"),
            make_btn("🛡️ ʜᴇʟᴘ 4 • ᴄʏʙᴇʀ & ᴏsɪɴᴛ", callback_data="open_help4_inline", color="primary")
        ],
        [
            make_btn("⬅️ ʙᴀᴄᴋ ᴛᴏ ʜᴏᴍᴇ", callback_data="back_to_clean_home", color="primary"),
            make_btn("🗑️ ᴄʟᴏsᴇ", callback_data="close_help3", color="danger")
        ]
    ])

@Client.on_message(filters.command(["help5", "nextgen", "aihub"], prefixes=["/", "!"]) & ~filters.forwarded, group=-10)
async def help5_cmd(client: Client, message: Message):
    await message.reply_text(get_help5_text(), reply_markup=get_help5_kb(), disable_web_page_preview=True)
    message.stop_propagation()

@Client.on_callback_query(filters.regex("^open_help5_inline$"), group=-10)
async def help5_inline_cb(client: Client, cq: CallbackQuery):
    await cq.message.edit_text(get_help5_text(), reply_markup=get_help5_kb(), disable_web_page_preview=True)
    await cq.answer("🚀 ʜᴇʟᴘ 5 • ɴᴇxᴛ-ɢᴇɴ ᴀɪ & ᴀʀᴄᴀᴅᴇ")

@Client.on_message(filters.command(["webgen", "makeapp", "webapp"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def webgen_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("💻 <b>ᴜsᴀɢᴇ :</b> <code>/webgen Neon Snake Game</code>")
        message.stop_propagation()
    idea = message.text.split(None, 1)[1].strip()
    st = await message.reply_text(f"💻 <b>ʙᴜɪʟᴅɪɴɢ ʟɪᴠᴇ ᴡᴇʙ ᴀᴘᴘ...</b>\n<i>{idea[:60]}</i>")
    prompt = (
        f"Build a complete dark-mode single-file HTML5/CSS/JS web app or game for: '{idea}'. "
        "Include inline CSS and JS, neon styling, and touch controls. Output ONLY valid HTML starting with <!DOCTYPE html>."
    )
    loop = asyncio.get_event_loop()
    html_code = await loop.run_in_executor(None, gemini_pro_task, prompt, False, 4000)
    await st.delete()
    if not html_code:
        await message.reply_text("❌ Web app generate nahi ho paya.")
        message.stop_propagation()

    html_code = re.sub(r"^```html\s*", "", html_code, flags=re.IGNORECASE)
    html_code = re.sub(r"```$", "", html_code).strip()
    os.makedirs("downloads", exist_ok=True)
    fname = re.sub(r"[^a-zA-Z0-9_-]", "_", idea)[:25] or "yuvii_app"
    fpath = f"downloads/{fname}.html"
    f = open(fpath, "w", encoding="utf-8")
    f.write(html_code)
    f.close()
    await message.reply_document(
        fpath,
        caption=f"💻 <b>「 ʏᴜᴠɪɪ ᴡᴇʙ ᴀᴘᴘ ʙᴜɪʟᴅᴇʀ 」</b>\n✨ <b>ᴘʀᴏᴊᴇᴄᴛ :</b> <i>{idea[:80]}</i>"
    )
    if os.path.exists(fpath):
        os.remove(fpath)
    message.stop_propagation()

@Client.on_message(filters.command(["podcast", "audiorev"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def podcast_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🎧 <b>ᴜsᴀɢᴇ :</b> <code>/podcast Fundamental Rights</code>")
        message.stop_propagation()
    topic = message.text.split(None, 1)[1].strip()
    st = await message.reply_text(f"🎧 <b>ᴀɪ ᴘᴏᴅᴄᴀsᴛ ʀᴇᴄᴏʀᴅ ʜᴏ ʀᴀʜᴀ ʜᴀɪ...</b>")
    prompt = (
        f"Create a crisp Hinglish audio revision script on '{topic}' for exam students. "
        "Write ONLY plain spoken sentences without markdown or emojis. Keep under 550 characters."
    )
    loop = asyncio.get_event_loop()
    script = await loop.run_in_executor(None, gemini_pro_task, prompt, True, 400)
    if not script:
        await st.edit_text("❌ Podcast generate nahi ho paya.")
        message.stop_propagation()

    clean_speech = re.sub(r"[*#_`~]", "", script)[:550]
    os.makedirs("downloads", exist_ok=True)
    mp3_path = f"downloads/pod_{message.from_user.id}.mp3"
    tts_url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={urllib.parse.quote(clean_speech)}&tl=hi&client=tw-ob"
    req = urllib.request.Request(tts_url, headers={"User-Agent": "Mozilla/5.0"})
    def save_pod():
        r = urllib.request.urlopen(req, timeout=12, context=CTX)
        out_f = open(mp3_path, "wb")
        out_f.write(r.read())
        out_f.close()
    await loop.run_in_executor(None, save_pod)
    await st.delete()
    await message.reply_audio(
        mp3_path,
        title=f"Yuvii Podcast - {topic[:30]}",
        performer="Yuvii Thakur AI Studio",
        caption=f"🎧 <b>「 ʏᴜᴠɪɪ ᴀɪ ʀᴇᴠɪsɪᴏɴ ᴘᴏᴅᴄᴀsᴛ 」</b>\n📌 <b>ᴛᴏᴘɪᴄ :</b> <i>{topic}</i>"
    )
    if os.path.exists(mp3_path):
        os.remove(mp3_path)
    message.stop_propagation()

@Client.on_message(filters.command(["code", "script", "codegen"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def codegen_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("⚙️ <b>ᴜsᴀɢᴇ :</b> <code>/code python Telegram bot</code>")
        message.stop_propagation()
    task = message.text.split(None, 1)[1].strip()
    st = await message.reply_text("⚙️ <b>ᴄᴏᴅᴇ ɢᴇɴᴇʀᴀᴛᴇ ʜᴏ ʀᴀʜᴀ ʜᴀɪ...</b>")
    prompt = f"Write clean, production-ready code for: '{task}'. Keep explanation minimal."
    loop = asyncio.get_event_loop()
    ans = await loop.run_in_executor(None, gemini_pro_task, prompt, False, 2000)
    await st.delete()
    if ans:
        await message.reply_text(f"⚙️ <b>「 ʏᴜᴠɪɪ ᴄᴏᴅᴇ ᴀʀᴄʜɪᴛᴇᴄᴛ 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{ans[:3800]}")
    message.stop_propagation()

@Client.on_message(filters.command(["analyze", "summarize", "tldr"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def analyze_cmd(client: Client, message: Message):
    target = message.text.split(None, 1)[1] if len(message.command) > 1 else (message.reply_to_message.text if message.reply_to_message else "")
    if not target:
        await message.reply_text("📑 <b>ᴜsᴀɢᴇ :</b> Kisi article link par reply karke <code>/analyze</code> likhein!")
        message.stop_propagation()
    st = await message.reply_text("📑 <b>ᴅᴇᴇᴘ ᴀɴᴀʟʏsɪs ʜᴏ ʀᴀʜᴀ ʜᴀɪ...</b>")
    prompt = f"Summarize into 6 crisp Hinglish bullet points:\n\n{target}"
    loop = asyncio.get_event_loop()
    ans = await loop.run_in_executor(None, gemini_pro_task, prompt, True, 1200)
    await st.delete()
    if ans:
        ans = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", ans)
        await message.reply_text(f"📑 <b>「 ʏᴜᴠɪɪ ᴅᴇᴇᴘ ᴀɴᴀʟʏᴢᴇʀ 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{ans[:3800]}", disable_web_page_preview=True)
    message.stop_propagation()
