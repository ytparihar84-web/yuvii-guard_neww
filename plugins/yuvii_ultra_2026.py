import os
import re
import ssl
import time
import random
import asyncio
import subprocess
import urllib.request
import urllib.parse
from pyrogram import Client, filters, enums
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

GIVEAWAYS = {}
AI_PROMPTS = {}

# ==========================================
# 1. /vnote — Convert Any Video into Telegram Round Circle Video Note
# ==========================================
@Client.on_message(filters.command(["vnote", "round", "circle"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def video_note_cmd(client: Client, message: Message):
    rep = message.reply_to_message
    if not rep or not rep.video:
        await message.reply_text("🎥 <b>ᴜsᴀɢᴇ :</b> Kisi chhoti video par reply karke <code>/vnote</code> likhein!")
        message.stop_propagation()

    st = await message.reply_text("🔄 <b>ᴄᴏɴᴠᴇʀᴛɪɴɢ ᴛᴏ ʀᴏᴜɴᴅ ᴠɪᴅᴇᴏ ɴᴏᴛᴇ...</b>")
    os.makedirs("downloads", exist_ok=True)
    src = await rep.download(file_name=f"downloads/vn_in_{message.from_user.id}.mp4")
    out = f"downloads/vn_out_{message.from_user.id}.mp4"
    try:
        cmd = [
            "ffmpeg", "-y", "-i", src, "-t", "55",
            "-vf", "crop='min(iw,ih)':'min(iw,ih)',scale=384:384",
            "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", out
        ]
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, lambda: subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        await st.delete()
        if os.path.exists(out):
            await message.reply_video_note(out)
        else:
            await message.reply_text("❌ Video convert nahi ho payi.")
    finally:
        for p in (src, out):
            if os.path.exists(p):
                os.remove(p)
    message.stop_propagation()

# ==========================================
# 2. /bass, /slowed, /8d — Real Studio Audio Effects (Reply to Audio/Voice)
# ==========================================
@Client.on_message(filters.command(["bass", "slowed", "8d"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def audio_fx_cmd(client: Client, message: Message):
    rep = message.reply_to_message
    if not rep or not (rep.audio or rep.voice):
        await message.reply_text("🎧 <b>ᴜsᴀɢᴇ :</b> Kisi song ya voice note par reply karke <code>/bass</code>, <code>/slowed</code> ya <code>/8d</code> likhein!")
        message.stop_propagation()

    fx = message.command[0].lower()
    st = await message.reply_text(f"🎚️ <b>ᴀᴘᴘʟʏɪɴɢ {fx.upper()} sᴛᴜᴅɪᴏ ᴇғғᴇᴄᴛ...</b>")
    os.makedirs("downloads", exist_ok=True)
    src = await rep.download(file_name=f"downloads/fx_in_{message.from_user.id}.mp3")
    out = f"downloads/fx_{fx}_{message.from_user.id}.mp3"

    filters_map = {
        "bass": "bass=g=14:f=110:w=0.6",
        "slowed": "asetrate=44100*0.86,aresample=44100,aecho=0.8:0.88:60:0.4",
        "8d": "apulsator=hz=0.125"
    }
    try:
        cmd = ["ffmpeg", "-y", "-i", src, "-af", filters_map[fx], "-b:a", "192k", out]
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, lambda: subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        await st.delete()
        if os.path.exists(out):
            await message.reply_audio(
                out,
                title=f"Yuvii {fx.upper()} Mix",
                performer="Yuvii Audio Studio",
                caption=f"🎧 <b>「 ʏᴜᴠɪɪ {fx.upper()} sᴛᴜᴅɪᴏ ᴍɪx 」</b>"
            )
        else:
            await message.reply_text("❌ Audio effect fail ho gaya.")
    finally:
        for p in (src, out):
            if os.path.exists(p):
                os.remove(p)
    message.stop_propagation()

# ==========================================
# 3. /aiimg [prompt] — Multi-Style AI Art Studio with Style Buttons
# ==========================================
@Client.on_message(filters.command(["aiimg", "studio"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def ai_studio_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🎨 <b>ᴜsᴀɢᴇ :</b> <code>/aiimg royal warrior lion in rain</code>")
        message.stop_propagation()
    prompt = message.text.split(None, 1)[1].strip()
    pid = f"{message.from_user.id}_{int(time.time())}"
    AI_PROMPTS[pid] = prompt
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📸 ʀᴇᴀʟɪsᴛɪᴄ 8ᴋ", callback_data=f"aistyle:real:{pid}"),
            InlineKeyboardButton("🎌 ᴀɴɪᴍᴇ ᴀʀᴛ", callback_data=f"aistyle:anime:{pid}")
        ],
        [
            InlineKeyboardButton("🌃 ᴄʏʙᴇʀᴘᴜɴᴋ ɴᴇᴏɴ", callback_data=f"aistyle:cyber:{pid}"),
            InlineKeyboardButton("👑 ʀᴏʏᴀʟ 3ᴅ", callback_data=f"aistyle:3d:{pid}")
        ]
    ])
    await message.reply_text(
        f"🎨 <b>「 ʏᴜᴠɪɪ ᴀɪ ᴀʀᴛ sᴛᴜᴅɪᴏ 」</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"✨ <b>ᴘʀᴏᴍᴘᴛ :</b> <i>{prompt[:100]}</i>\n"
        f"👇 <i>ɴɪᴄʜᴇ sᴇ ᴀᴘɴᴀ ғᴀᴠᴏʀɪᴛᴇ sᴛʏʟᴇ ᴄʜᴜɴᴇɪɴ :</i>",
        reply_markup=kb
    )
    message.stop_propagation()

@Client.on_callback_query(filters.regex(r"^aistyle:"), group=-10)
async def ai_style_cb(client: Client, cq: CallbackQuery):
    _, style, pid = cq.data.split(":", 2)
    base_prompt = AI_PROMPTS.get(pid)
    if not base_prompt:
        await cq.answer("❌ Prompt expire ho gaya, dobara /aiimg likhein!", show_alert=True)
        return
    style_tags = {
        "real": "photorealistic, 8k uhd, cinematic lighting, hyperdetailed",
        "anime": "masterpiece anime art style, vibrant colors, studio ghibli & ufotable lighting",
        "cyber": "cyberpunk neon city aesthetic, glowing blue and magenta lights, futuristic",
        "3d": "unreal engine 5 3d render, royal gold and dark obsidian aesthetic, octane render"
    }
    full_p = f"{base_prompt}, {style_tags.get(style, '')}"
    await cq.message.edit_text(f"⏳ <b>ɢᴇɴᴇʀᴀᴛɪɴɢ {style.upper()} ʜᴅ ᴀʀᴛᴡᴏʀᴋ...</b>")
    os.makedirs("downloads", exist_ok=True)
    img_path = f"downloads/st_{pid}.jpg"
    url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(full_p)}?width=1024&height=1024&seed={random.randint(1,99999)}&nologo=true"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    loop = asyncio.get_event_loop()
    try:
        def dl():
            with urllib.request.urlopen(req, timeout=25, context=CTX) as r, open(img_path, "wb") as f:
                f.write(r.read())
        await loop.run_in_executor(None, dl)
        await cq.message.delete()
        await client.send_photo(
            cq.message.chat.id,
            img_path,
            caption=f"🎨 <b>「 ʏᴜᴠɪɪ ᴀɪ • {style.upper()} ᴇᴅɪᴛɪᴏɴ 」</b>\n✨ <i>{base_prompt[:120]}</i>"
        )
    except Exception as e:
        await cq.message.edit_text(f"❌ Server busy, dobara try karein: <code>{e}</code>")
    finally:
        if os.path.exists(img_path):
            os.remove(img_path)

# ==========================================
# 4. /giveaway [minutes] [prize] — Live Group Giveaway & Auto-Winner
# ==========================================
@Client.on_message(filters.command(["giveaway", "gw"], prefixes=["/", "!"]) & filters.group, group=-4)
async def giveaway_cmd(client: Client, message: Message):
    if len(message.command) < 3 or not message.command[1].isdigit():
        await message.reply_text("🎉 <b>ᴜsᴀɢᴇ :</b> <code>/giveaway 2 5000 Royal Coins</code> (2 = minutes)")
        message.stop_propagation()
    mins = max(1, min(60, int(message.command[1])))
    prize = message.text.split(None, 2)[2]
    gid = f"{message.chat.id}_{int(time.time())}"
    GIVEAWAYS[gid] = {"users": {}, "prize": prize, "active": True}

    kb = InlineKeyboardMarkup([[InlineKeyboardButton("🎉 ᴊᴏɪɴ ɢɪᴠᴇᴀᴡᴀʏ (0)", callback_data=f"gwjoin:{gid}")]])
    msg = await message.reply_text(
        f"🎁 <b>「 ʏᴜᴠɪɪ ʀᴏʏᴀʟ ɢɪᴠᴇᴀᴡᴀʏ 」</b> 👑\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"🏆 <b>ᴘʀɪᴢᴇ :</b> <b>{prize}</b>\n"
        f"⏳ <b>ᴛɪᴍᴇ :</b> <code>{mins} ᴍɪɴᴜᴛᴇ(s)</code>\n"
        f"👤 <b>ʜᴏsᴛ :</b> {message.from_user.mention}\n\n"
        f"👇 <i>ᴇɴᴛᴇʀ ᴋᴀʀɴᴇ ᴋᴇ ʟɪʏᴇ ɴɪᴄʜᴇ ʙᴜᴛᴛᴏɴ ᴅᴀʙᴀʏᴇɪɴ!</i>",
        reply_markup=kb
    )
    message.stop_propagation()

    await asyncio.sleep(mins * 60)
    gw = GIVEAWAYS.get(gid)
    if not gw:
        return
    gw["active"] = False
    participants = list(gw["users"].items())
    if not participants:
        await msg.edit_text(f"😢 <b>ɢɪᴠᴇᴀᴡᴀʏ ᴇɴᴅᴇᴅ!</b> Koi bhi participant join nahi hua.")
        return
    win_id, win_mention = random.choice(participants)
    await msg.edit_text(
        f"🎊 <b>「 ɢɪᴠᴇᴀᴡᴀʏ ᴡɪɴɴᴇʀ ᴀɴɴᴏᴜɴᴄᴇᴅ 」</b> 🏆\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"🥇 <b>ᴡɪɴɴᴇʀ :</b> {win_mention}\n"
        f"🎁 <b>ᴘʀɪᴢᴇ :</b> <b>{prize}</b>\n"
        f"👥 <b>ᴛᴏᴛᴀʟ ᴇɴᴛʀɪᴇs :</b> <code>{len(participants)}</code>"
    )

@Client.on_callback_query(filters.regex(r"^gwjoin:"), group=-10)
async def gw_join_cb(client: Client, cq: CallbackQuery):
    gid = cq.data.split(":", 1)[1]
    gw = GIVEAWAYS.get(gid)
    if not gw or not gw["active"]:
        await cq.answer("❌ Ye giveaway khatam ho chuka hai!", show_alert=True)
        return
    uid = cq.from_user.id
    if uid in gw["users"]:
        await cq.answer("✅ Aap pehle se is giveaway me join hain!", show_alert=True)
        return
    gw["users"][uid] = cq.from_user.mention
    kb = InlineKeyboardMarkup([[InlineKeyboardButton(f"🎉 ᴊᴏɪɴ ɢɪᴠᴇᴀᴡᴀʏ ({len(gw['users'])})", callback_data=f"gwjoin:{gid}")]])
    try:
        await cq.message.edit_reply_markup(reply_markup=kb)
    except Exception:
        pass
    await cq.answer("🎉 Entry Confirmed! Good luck!", show_alert=True)
