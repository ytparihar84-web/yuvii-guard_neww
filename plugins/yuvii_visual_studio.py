import os
import re
import time
import math
import random
import asyncio
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps
from pyrogram import Client, filters
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

OWNER_ID = 8790453568

def get_font(size: int):
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def make_circle_avatar(img_path: str, size: int) -> Image.Image:
    im = Image.open(img_path).convert("RGBA").resize((size, size))
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size, size), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out

# ==========================================
# 1. /quote or /q (Reply to ANY message -> QuotLy-Style Aesthetic Sticker!)
# ==========================================
@Client.on_message(filters.command(["quote", "q", "quotly"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def quotly_sticker_cmd(client: Client, message: Message):
    rep = message.reply_to_message
    if not rep or not (rep.text or rep.caption):
        await message.reply_text("💬 <b>ᴜsᴀɢᴇ :</b> Kisi dost ke message par reply karke <code>/q</code> ya <code>/quote</code> likhein—main uska aesthetic sticker bana dunga!")
        message.stop_propagation()

    user = rep.from_user
    uname = (user.first_name if user else "Member")[:22]
    msg_txt = (rep.text or rep.caption)[:180]

    os.makedirs("downloads", exist_ok=True)
    av_path = f"downloads/av_{message.from_user.id}.jpg"
    webp_path = f"downloads/quote_{message.from_user.id}_{int(time.time())}.webp"

    has_av = False
    if user:
        photos = [p async for p in client.get_chat_photos(user.id, limit=1)]
        if photos:
            await client.download_media(photos[0].file_id, file_name=av_path)
            has_av = os.path.exists(av_path)

    # Wrap text into lines
    words = msg_txt.split()
    lines, cur = [], ""
    for w in words:
        if len(cur + " " + w) <= 28:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    lines = lines[:6]

    box_h = max(140, 85 + len(lines) * 32)
    W, H = 512, box_h
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    # Avatar
    if has_av:
        av = make_circle_avatar(av_path, 76)
        canvas.paste(av, (12, 16), av)
    else:
        draw.ellipse((12, 16, 88, 92), fill=(0, 210, 255, 255))
        draw.text((38, 36), uname[0].upper(), fill=(10, 10, 15, 255), font=get_font(34))

    # Dark OLED Speech Bubble with Neon Cyan Border
    draw.rounded_rectangle((102, 10, W - 12, H - 10), radius=24, fill=(14, 17, 26, 248), outline=(0, 230, 255, 220), width=2)
    draw.text((122, 22), uname, fill=(0, 235, 255, 255), font=get_font(22))

    y_pos = 56
    f_body = get_font(21)
    for ln in lines:
        draw.text((122, y_pos), ln, fill=(245, 247, 250, 255), font=f_body)
        y_pos += 30

    canvas.save(webp_path, "WEBP")
    await message.reply_sticker(webp_path)

    for p in (av_path, webp_path):
        if os.path.exists(p):
            os.remove(p)
    message.stop_propagation()

# ==========================================
# 2. /profile or /card (HD Cyber Rank & Wallet Visual Card!)
# ==========================================
@Client.on_message(filters.command(["profile", "card", "rank"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def cyber_profile_card_cmd(client: Client, message: Message):
    from plugins.yuvii_mega_experience import get_bal
    target = message.reply_to_message.from_user if (message.reply_to_message and message.reply_to_message.from_user) else message.from_user
    coins = get_bal(target.id)
    level = max(1, coins // 250)
    progress = min(1.0, (coins % 250) / 250.0)

    os.makedirs("downloads", exist_ok=True)
    av_path = f"downloads/p_av_{target.id}.jpg"
    card_path = f"downloads/card_{target.id}.png"

    photos = [p async for p in client.get_chat_photos(target.id, limit=1)]
    has_av = False
    if photos:
        await client.download_media(photos[0].file_id, file_name=av_path)
        has_av = os.path.exists(av_path)

    W, H = 800, 340
    img = Image.new("RGBA", (W, H), (8, 10, 18, 255))
    draw = ImageDraw.Draw(img)

    # Outer Neon Frame
    draw.rounded_rectangle((14, 14, W - 14, H - 14), radius=28, fill=(14, 18, 30, 255), outline=(0, 225, 255, 255), width=3)
    draw.rounded_rectangle((24, 24, W - 24, H - 24), radius=22, outline=(255, 0, 128, 130), width=1)

    if has_av:
        av = make_circle_avatar(av_path, 165)
        draw.ellipse((46, 82, 222, 258), outline=(0, 235, 255, 255), width=4)
        img.paste(av, (52, 88), av)
    else:
        draw.ellipse((52, 88, 217, 253), fill=(0, 210, 255, 255))

    role = "ROYAL CREATOR" if target.id == OWNER_ID else "VIP MEMBER"
    draw.text((255, 48), "YUVII THAKUR // IDENTITY CARD", fill=(0, 235, 255, 255), font=get_font(20))
    draw.text((255, 86), (target.first_name or "User")[:20], fill=(255, 255, 255, 255), font=get_font(38))
    draw.text((255, 138), f"ID: {target.id}   |   {role}", fill=(170, 185, 210, 255), font=get_font(20))
    draw.text((255, 180), f"VAULT COINS: {coins:,}   •   LEVEL {level}", fill=(255, 215, 0, 255), font=get_font(24))

    # XP Progress Bar
    draw.rounded_rectangle((255, 230, 735, 258), radius=14, fill=(30, 36, 56, 255))
    bar_w = max(28, int(480 * progress))
    draw.rounded_rectangle((255, 230, 255 + bar_w, 258), radius=14, fill=(0, 235, 255, 255))
    draw.text((255, 274), "POWERED BY @THAKUR_YUVII", fill=(120, 135, 160, 255), font=get_font(16))

    img.save(card_path, "PNG")
    await message.reply_photo(card_path, caption=f"🪪 <b>「 ʏᴜᴠɪɪ ᴄʏʙᴇʀ ᴘʀᴏғɪʟᴇ ᴄᴀʀᴅ 」</b> — {target.mention}")

    for p in (av_path, card_path):
        if os.path.exists(p):
            os.remove(p)
    message.stop_propagation()

# ==========================================
# 3. /ship (Reply to friend -> Visual Love/Friendship Meter Card!)
# ==========================================
@Client.on_message(filters.command(["ship", "love", "match"], prefixes=["/", "!"]) & filters.group, group=-4)
async def visual_ship_cmd(client: Client, message: Message):
    u1 = message.from_user
    u2 = message.reply_to_message.from_user if (message.reply_to_message and message.reply_to_message.from_user) else None
    if not u2 or u2.id == u1.id:
        await message.reply_text("💘 Kisi member par reply karke <code>/ship</code> likhein!")
        message.stop_propagation()

    pct = random.randint(15, 100)
    os.makedirs("downloads", exist_ok=True)
    p1_av = f"downloads/s1_{u1.id}.jpg"
    p2_av = f"downloads/s2_{u2.id}.jpg"
    out_card = f"downloads/ship_{u1.id}_{u2.id}.png"

    for usr, fp in [(u1, p1_av), (u2, p2_av)]:
        ph = [p async for p in client.get_chat_photos(usr.id, limit=1)]
        if ph:
            await client.download_media(ph[0].file_id, file_name=fp)

    W, H = 760, 320
    img = Image.new("RGBA", (W, H), (12, 8, 22, 255))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((12, 12, W - 12, H - 12), radius=26, fill=(20, 12, 34, 255), outline=(255, 50, 130, 255), width=3)

    if os.path.exists(p1_av):
        img.paste(make_circle_avatar(p1_av, 150), (65, 65), make_circle_avatar(p1_av, 150))
    else:
        draw.ellipse((65, 65, 215, 215), fill=(255, 70, 140, 255))

    if os.path.exists(p2_av):
        img.paste(make_circle_avatar(p2_av, 150), (545, 65), make_circle_avatar(p2_av, 150))
    else:
        draw.ellipse((545, 65, 695, 215), fill=(0, 210, 255, 255))

    draw.text((315, 95), f"{pct}%", fill=(255, 80, 150, 255), font=get_font(56))
    status = "SOULMATES" if pct >= 80 else ("BEST DUO" if pct >= 50 else "TOM & JERRY")
    draw.text((295, 175), status, fill=(255, 255, 255, 255), font=get_font(24))
    draw.text((220, 245), f"{u1.first_name[:12]}  x  {u2.first_name[:12]}", fill=(210, 215, 230, 255), font=get_font(24))

    img.save(out_card, "PNG")
    await message.reply_photo(out_card, caption=f"💘 <b>{u1.mention} ❤️ {u2.mention} = {pct}% ({status})</b>")

    for p in (p1_av, p2_av, out_card):
        if os.path.exists(p):
            os.remove(p)
    message.stop_propagation()

# ==========================================
# 4. /ytdl [song/link] — Direct Inline MP3 & Video Downloader
# ==========================================
YTDL_QUERIES = {}

@Client.on_message(filters.command(["ytdl", "songdl", "vid"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def ytdl_prompt_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("📥 <b>ᴜsᴀɢᴇ :</b> <code>/ytdl Tu Jo Mila Bajrangi Bhaijaan</code>")
        message.stop_propagation()
    q = message.text.split(None, 1)[1].strip()
    yid = f"{message.from_user.id}_{int(time.time())}"
    YTDL_QUERIES[yid] = q
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("🎵 ᴅᴏᴡɴʟᴏᴀᴅ ᴍᴘ3 ᴀᴜᴅɪᴏ", callback_data=f"ytgo:mp3:{yid}"),
        InlineKeyboardButton("🎬 ᴅᴏᴡɴʟᴏᴀᴅ ᴍᴘ4 ᴠɪᴅᴇᴏ", callback_data=f"ytgo:mp4:{yid}")
    ]])
    await message.reply_text(
        f"📥 <b>「 ʏᴜᴠɪɪ ᴍᴇᴅɪᴀ ᴅᴏᴡɴʟᴏᴀᴅᴇʀ 」</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"🔎 <b>ǫᴜᴇʀʏ :</b> <i>{q[:90]}</i>\n"
        f"👇 <i>ғᴏʀᴍᴀᴛ ᴄʜᴜɴᴇɪɴ :</i>",
        reply_markup=kb
    )
    message.stop_propagation()

@Client.on_callback_query(filters.regex(r"^ytgo:"), group=-10)
async def ytdl_exec_cb(client: Client, cq: CallbackQuery):
    _, fmt, yid = cq.data.split(":", 2)
    q = YTDL_QUERIES.get(yid)
    if not q:
        await cq.answer("❌ Request expire ho gaya!", show_alert=True)
        return
    await cq.message.edit_text(f"⏳ <b>ᴅᴏᴡɴʟᴏᴀᴅɪɴɢ {fmt.upper()}...</b> <i>(Please wait 10-15s)</i>")
    os.makedirs("downloads", exist_ok=True)
    target = q if q.startswith("http") else f"ytsearch1:{q}"
    out_tpl = f"downloads/dl_{yid}.%(ext)s"
    loop = asyncio.get_event_loop()

    try:
        if fmt == "mp3":
            cmd = ["yt-dlp", "-x", "--audio-format", "mp3", "--audio-quality", "0", "--max-filesize", "45M", "-o", out_tpl, target]
        else:
            cmd = ["yt-dlp", "-f", "best[ext=mp4][height<=720]/best[ext=mp4]", "--max-filesize", "48M", "-o", out_tpl, target]
        await loop.run_in_executor(None, lambda: subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60))

        found_file = None
        for fn in os.listdir("downloads"):
            if fn.startswith(f"dl_{yid}."):
                found_file = os.path.join("downloads", fn)
                break

        if not found_file:
            await cq.message.edit_text("❌ File download nahi ho payi (ya 50MB limit se badi hai).")
            return

        await cq.message.delete()
        if fmt == "mp3":
            await client.send_audio(cq.message.chat.id, found_file, caption=f"🎵 <b>{q[:80]}</b>\n👑 <i>ʏᴜᴠɪɪ ᴍᴇᴅɪᴀ ᴇɴɢɪɴᴇ</i>")
        else:
            await client.send_video(cq.message.chat.id, found_file, caption=f"🎬 <b>{q[:80]}</b>\n👑 <i>ʏᴜᴠɪɪ ᴍᴇᴅɪᴀ ᴇɴɢɪɴᴇ</i>")
    except Exception as e:
        await cq.message.edit_text(f"❌ Download error: <code>{e}</code>")
    finally:
        for fn in os.listdir("downloads"):
            if fn.startswith(f"dl_{yid}."):
                try:
                    os.remove(os.path.join("downloads", fn))
                except Exception:
                    pass
