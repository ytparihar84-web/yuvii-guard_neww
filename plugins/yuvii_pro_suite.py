import os
import re
import ssl
import time
import json
import base64
import secrets
import string
import shutil
import socket
import hashlib
import asyncio
import platform
import urllib.request
import urllib.parse
from pyrogram import Client, filters, enums
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

OWNER_ID = 8790453568
BOOT_TIME = time.time()

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

def make_btn(text, callback_data=None, url=None, color="primary"):
    try:
        style_map = {
            "success": enums.ButtonStyle.SUCCESS,
            "danger": enums.ButtonStyle.DANGER,
            "primary": enums.ButtonStyle.PRIMARY,
        }
        st = style_map.get(color)
        if url:
            return InlineKeyboardButton(text, url=url, style=st)
        return InlineKeyboardButton(text, callback_data=callback_data, style=st)
    except Exception:
        if url:
            return InlineKeyboardButton(text, url=url)
        return InlineKeyboardButton(text, callback_data=callback_data)

def format_uptime(seconds):
    s = int(seconds)
    d, s = divmod(s, 86400)
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    parts = []
    if d: parts.append(f"{d}d")
    if h: parts.append(f"{h}h")
    if m: parts.append(f"{m}m")
    parts.append(f"{s}s")
    return " ".join(parts)

def get_clean_start_ui(user_mention, bot_username):
    text = (
        f"ʜᴇʏ {user_mention} ❄️\n\n"
        f"๏ ᴛʜɪs ɪs <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ✘ ᴜʟᴛʀᴀ sᴜɪᴛᴇ 👑 」</b> !\n\n"
        f"➻ <i>ᴀ ғᴀsᴛ & ᴘᴏᴡᴇʀғᴜʟ ᴛᴇʟᴇɢʀᴀᴍ ᴠᴄ ᴍᴜsɪᴄ ᴘʟᴀʏᴇʀ, ᴀɪ, sᴛᴜᴅʏ & ᴘʀᴏ sᴏғᴛᴡᴀʀᴇ.</i>\n\n"
        f"<code>┌──────────────────────────┐</code>\n"
        f"<code>├★ ᴏᴡɴᴇʀ   :</code> @THAKUR_YUVII\n"
        f"<code>├★ ᴜᴘᴅᴀᴛᴇs :</code> @u_p_d_a_ted\n"
        f"<code>├★ sᴜᴘᴘᴏʀᴛ :</code> <a href='https://t.me/+2gBx8WQed8o3MTlk'>ᴊᴏɪɴ sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ</a>\n"
        f"<code>└──────────────────────────┘</code>\n\n"
        f"๏ ᴄʟɪᴄᴋ ᴏɴ ᴛʜᴇ ʙᴜᴛᴛᴏɴs ʙᴇʟᴏᴡ ᴛᴏ ᴇxᴘʟᴏʀᴇ ᴀʟʟ ᴍᴏᴅᴜʟᴇs & ᴄᴏᴍᴍᴀɴᴅs."
    )
    kb = InlineKeyboardMarkup([
        [make_btn("➕ ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ ➕", url=f"https://t.me/{bot_username}?startgroup=true", color="success")],
        [
            make_btn("📚 ʜᴇʟᴘ 1 • ᴍᴜsɪᴄ & ɢᴜᴀʀᴅ", callback_data="help_main", color="primary"),
            make_btn("🔥 ʜᴇʟᴘ 2 • ᴜʟᴛʀᴀ ᴠɪᴘ", callback_data="help_2", color="danger")
        ],
        [
            make_btn("🎓 ʜᴇʟᴘ 3 • sᴛᴜᴅʏ & ᴀɪ", callback_data="open_help3_inline", color="success"),
            make_btn("⚡ ʜᴇʟᴘ 4 • ᴘᴏᴡᴇʀ ᴘᴀᴄᴋ", callback_data="open_help4_inline", color="primary")
        ],
        [
            make_btn("🌟 ʜᴇʟᴘ 5 • ᴠɪʀᴀʟ & ᴛʀᴇɴᴅɪɴɢ 👑", callback_data="open_help5_inline", color="danger")
        ],
        [
            make_btn("👑 ᴏᴡɴᴇʀ", url="https://t.me/THAKUR_YUVII", color="primary"),
            make_btn("💬 sᴜᴘᴘᴏʀᴛ", url="https://t.me/+2gBx8WQed8o3MTlk", color="success"),
            make_btn("📢 ᴜᴘᴅᴀᴛᴇs", url="https://t.me/u_p_d_a_ted", color="primary")
        ]
    ])
    return text, kb

def get_help4_text():
    return (
        "⚡ <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ • ᴘᴏᴡᴇʀ ᴘᴀᴄᴋ & ᴄʏʙᴇʀ sᴜɪᴛᴇ (ʜᴇʟᴘ 4) 」</b> 👑\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"

        "📸 <b>1. ᴠɪsɪᴏɴ ᴀɪ, ᴘᴅғ & ᴍᴇᴅɪᴀ ᴛᴏᴏʟs :</b>\n\n"
        "  • <code>/ocr</code> (ʀᴇᴘʟʏ ᴛᴏ ᴘʜᴏᴛᴏ)\n"
        "    ╰ <i>ᴇxᴛʀᴀᴄᴛ ᴛᴇxᴛ & ɴᴏᴛᴇs ғʀᴏᴍ ᴀɴʏ ɪᴍᴀɢᴇ</i>\n\n"
        "  • <code>/imgsolve</code> (ʀᴇᴘʟʏ ᴛᴏ ǫᴜᴇsᴛɪᴏɴ ᴘʜᴏᴛᴏ)\n"
        "    ╰ <i>sᴏʟᴠᴇ ᴍᴀᴛʜ & sᴄɪᴇɴᴄᴇ ᴘʜᴏᴛᴏs sᴛᴇᴘ-ʙʏ-sᴛᴇᴘ</i>\n\n"
        "  • <code>/pdf [ᴛɪᴛʟᴇ]</code> (ʀᴇᴘʟʏ ᴛᴏ ᴛᴇxᴛ)\n"
        "    ╰ <i>ᴄᴏɴᴠᴇʀᴛ ɴᴏᴛᴇs & ᴛᴇxᴛ ɪɴᴛᴏ ᴄʟᴇᴀɴ sᴛᴜᴅʏ ᴘᴅғ</i>\n\n"
        "  • <code>/sticker</code> (ʀᴇᴘʟʏ ᴛᴏ ᴘʜᴏᴛᴏ) • <code>/tts [ᴛᴇxᴛ]</code>\n"
        "    ╰ <i>ɪɴsᴛᴀɴᴛ sᴛɪᴄᴋᴇʀ ᴍᴀᴋᴇʀ & ʜɪɴᴅɪ ᴠᴏɪᴄᴇ sᴘᴇᴀᴋᴇʀ</i>\n\n"

        "🕵️ <b>2. ᴘᴜʙʟɪᴄ ᴏsɪɴᴛ & ɴᴇᴛᴡᴏʀᴋ ʀᴇᴄᴏɴ :</b>\n\n"
        "  • <code>/tginfo [@ᴜsᴇʀ]</code> • <code>/social [ᴜsᴇʀɴᴀᴍᴇ]</code>\n"
        "    ╰ <i>ᴛᴇʟᴇɢʀᴀᴍ ᴘʀᴏғɪʟᴇ ɪɴᴛᴇʟ & sᴏᴄɪᴀʟ ʜᴀɴᴅʟᴇ ғɪɴᴅᴇʀ</i>\n\n"
        "  • <code>/whois [ᴅᴏᴍᴀɪɴ]</code> • <code>/subdomains [ᴅᴏᴍᴀɪɴ]</code>\n"
        "    ╰ <i>ᴅᴏᴍᴀɪɴ ʀᴇɢɪsᴛʀᴀʀ & ᴘᴜʙʟɪᴄ sᴜʙᴅᴏᴍᴀɪɴ sᴄᴀɴɴᴇʀ</i>\n\n"
        "  • <code>/portscan [ɪᴘ/ʜᴏsᴛ]</code> • <code>/sechead [ᴜʀʟ]</code>\n"
        "    ╰ <i>ᴛᴄᴘ ᴘᴏʀᴛ ʀᴇᴄᴏɴ & ᴡᴇʙsɪᴛᴇ sᴇᴄᴜʀɪᴛʏ ᴀᴜᴅɪᴛ</i>\n\n"
        "  • <code>/ip [ɪᴘ/ʜᴏsᴛ]</code> • <code>/ssl [ᴅᴏᴍᴀɪɴ]</code> • <code>/cve [ᴛᴏᴘɪᴄ]</code>\n"
        "    ╰ <i>ɢᴇᴏ-ɪᴘ ɪsᴘ ʟᴏᴏᴋᴜᴘ, ssʟ ᴄᴇʀᴛ & 2026 ᴄᴠᴇ ɪɴᴛᴇʟ</i>\n\n"

        "🖥️ <b>3. ɢʀᴏᴜᴘ ɢᴜᴀʀᴅ, ᴄʀʏᴘᴛᴏ & sʏsᴛᴇᴍ :</b>\n\n"
        "  • <code>/antilink on/off</code> • <code>/welcome on/off</code>\n"
        "    ╰ <i>ᴀᴜᴛᴏ-ᴅᴇʟᴇᴛᴇ sᴘᴀᴍ ʟɪɴᴋs & ʀᴏʏᴀʟ ᴡᴇʟᴄᴏᴍᴇ ᴄᴀʀᴅ</i>\n\n"
        "  • <code>/jwt</code> • <code>/hash</code> • <code>/cipher</code> • <code>/cidr</code>\n"
        "    ╰ <i>ᴊᴡᴛ ᴅᴇᴄᴏᴅᴇʀ, sʜᴀ256, ᴄᴀᴇsᴀʀ ᴄɪᴘʜᴇʀ & sᴜʙɴᴇᴛ ᴄᴀʟᴄ</i>\n\n"
        "  • <code>/sys</code> • <code>/ping</code> • <code>/short</code> • <code>/pass</code> • <code>/qr</code>\n"
        "    ╰ <i>sᴇʀᴠᴇʀ ᴛᴇʟᴇᴍᴇᴛʀʏ, ᴜʀʟ sʜᴏʀᴛᴇɴᴇʀ & ǫʀ ɢᴇɴᴇʀᴀᴛᴏʀ</i>\n\n"

                "🎮 <b>4. ʟɪᴠᴇ ɢᴀᴍᴇs, ᴇᴄᴏɴᴏᴍʏ & ᴍᴇᴍᴇ sᴛᴜᴅɪᴏ :</b>\n\n"
        "  • <code>/wordle</code> • <code>/duel [ᴄᴏɪɴs]</code> • <code>/rob</code>\n"
        "    ╰ <i>ʟɪᴠᴇ ᴡᴏʀᴅʟᴇ, 1ᴠ1 ᴀʀᴇɴᴀ ғɪɢʜᴛ & ᴠᴀᴜʟᴛ ʜᴇɪsᴛ</i>\n\n"
        "  • <code>/daily</code> • <code>/bal</code> • <code>/rich</code> • <code>/meme [ᴛᴏᴘ | ʙᴏᴛ]</code>\n"
        "    ╰ <i>ʀᴏʏᴀʟ ᴄᴏɪɴs, ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ & ʜᴅ ᴍᴇᴍᴇ ᴍᴀᴋᴇʀ</i>\n\n" 
                "👑 <b>5. ᴏᴡɴᴇʀ-ᴏɴʟʏ ʀᴏʏᴀʟ ᴄᴏɴᴛʀᴏʟs :</b>\n\n"
        "  • <code>/spam [1-30] [ᴛᴇxᴛ]</code> • <code>/stopspam</code>\n"
        "    ╰ <i>ᴏᴡɴᴇʀ-ᴏɴʟʏ ᴍᴇssᴀɢᴇ ʀᴇᴘᴇᴀᴛᴇʀ & ɪɴsᴛᴀɴᴛ sᴛᴏᴘ</i>\n\n"
        "  • <code>/raid on/off</code> • <code>/purge</code> (ʀᴇᴘʟʏ)\n"
        "    ╰ <i>ɢʀᴏᴜᴘ ʟᴏᴄᴋᴅᴏᴡɴ sʜɪᴇʟᴅ & ʙᴜʟᴋ ᴍᴇssᴀɢᴇ ᴄʟᴇᴀɴᴇʀ</i>\n\n"
        "  • <code>/banprank [@ᴜsᴇʀ]</code>\n"
        "    ╰ <i>ʀᴏʏᴀʟ ᴛᴇʀᴍɪɴᴀʟ sᴛʀɪᴋᴇ sɪᴍᴜʟᴀᴛɪᴏɴ ᴘʀᴀɴᴋ</i>\n\n" 
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
        "👑 <i>ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ᴏs • sᴏғᴛᴡᴀʀᴇ ᴇᴅɪᴛɪᴏɴ</i>"
    )

def get_help4_kb():
    return InlineKeyboardMarkup([
        [
            make_btn("🖥️ ʟɪᴠᴇ sᴇʀᴠᴇʀ sᴛᴀᴛs", callback_data="pro_sys_stats", color="success"),
            make_btn("🎓 ᴏᴘᴇɴ ʜᴇʟᴘ 3", callback_data="open_help3_inline", color="primary")
        ],
        [
            make_btn("⬅️ ʙᴀᴄᴋ ᴛᴏ ʜᴏᴍᴇ", callback_data="back_to_clean_home", color="primary"),
            make_btn("🗑️ ᴄʟᴏsᴇ", callback_data="close_help3", color="danger")
        ]
    ])

def get_help3_kb():
    return InlineKeyboardMarkup([
        [
            make_btn("🧠 ǫᴜɪᴢ & ɴᴏᴛᴇs ɢᴜɪᴅᴇ", callback_data="open_study_help", color="primary"),
            make_btn("⚡ ʟɪᴠᴇ ᴀɪ & ᴛᴏᴏʟs", callback_data="open_ai_tools_help", color="success")
        ],
        [
            make_btn("👑 ʀᴏʏᴀʟ ᴏᴡɴᴇʀ", url="https://t.me/THAKUR_YUVII", color="primary"),
            make_btn("💬 sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ", url="https://t.me/+2gBx8WQed8o3MTlk", color="success")
        ],
        [
            make_btn("⬅️ ʙᴀᴄᴋ ᴛᴏ ʜᴏᴍᴇ", callback_data="back_to_clean_home", color="primary"),
            make_btn("🗑️ ᴄʟᴏsᴇ", callback_data="close_help3", color="danger")
        ]
    ])

@Client.on_message(filters.command("start", prefixes=["/", "!"]) & ~filters.forwarded, group=-10)
async def master_clean_start(client: Client, message: Message):
    me = await client.get_me()
    mention = message.from_user.mention if message.from_user else "User"
    txt, kb = get_clean_start_ui(mention, me.username)
    await message.reply_text(txt, reply_markup=kb, disable_web_page_preview=True)
    message.stop_propagation()

@Client.on_message(filters.command(["help3", "viphelp", "studyhelp"], prefixes=["/", "!"]) & ~filters.forwarded, group=-10)
async def fast_help3_cmd(client: Client, message: Message):
    from plugins.help3_premium import get_help3_text
    await message.reply_text(get_help3_text(), reply_markup=get_help3_kb(), disable_web_page_preview=True)
    message.stop_propagation()

@Client.on_message(filters.command(["help4", "pro", "tools"], prefixes=["/", "!"]) & ~filters.forwarded, group=-10)
async def fast_help4_cmd(client: Client, message: Message):
    await message.reply_text(get_help4_text(), reply_markup=get_help4_kb(), disable_web_page_preview=True)
    message.stop_propagation()

@Client.on_callback_query(filters.regex("^(open_help3|open_help3_inline|open_help4_inline|back_to_clean_home|pro_sys_stats|close_help3)$"), group=-10)
async def master_nav_callbacks(client: Client, cq: CallbackQuery):
    data = cq.data
    if data == "close_help3":
        await cq.message.delete()
        return
    elif data == "open_help4_inline":
        await cq.message.edit_text(get_help4_text(), reply_markup=get_help4_kb(), disable_web_page_preview=True)
    elif data in ("open_help3", "open_help3_inline"):
        from plugins.help3_premium import get_help3_text
        await cq.message.edit_text(get_help3_text(), reply_markup=get_help3_kb(), disable_web_page_preview=True)
    elif data == "back_to_clean_home":
        me = await client.get_me()
        mention = cq.from_user.mention if cq.from_user else "User"
        txt, kb = get_clean_start_ui(mention, me.username)
        await cq.message.edit_text(txt, reply_markup=kb, disable_web_page_preview=True)
    elif data == "pro_sys_stats":
        up = format_uptime(time.time() - BOOT_TIME)
        total, used, free = shutil.disk_usage("/")
        txt = (
            "🖥️ <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ • sʏsᴛᴇᴍ ᴛᴇʟᴇᴍᴇᴛʀʏ 」</b>\n"
            "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"⚙️ <b>ᴏs :</b> <code>{platform.system()} {platform.release()[:18]}</code>\n"
            f"🐍 <b>ᴘʏᴛʜᴏɴ :</b> <code>{platform.python_version()}</code>\n"
            f"💾 <b>sᴛᴏʀᴀɢᴇ :</b> <code>{used // (2**30)}GB / {total // (2**30)}GB</code>\n"
            f"⏱️ <b>ᴜᴘᴛɪᴍᴇ :</b> <code>{up}</code>\n"
            f"👑 <b>ᴏᴡɴᴇʀ :</b> @THAKUR_YUVII\n"
            "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>"
        )
        kb = InlineKeyboardMarkup([[make_btn("⬅️ ʙᴀᴄᴋ ᴛᴏ ʜᴇʟᴘ 4", callback_data="open_help4_inline", color="primary")]])
        await cq.message.edit_text(txt, reply_markup=kb, disable_web_page_preview=True)
    await cq.answer()

@Client.on_message(filters.command(["ip", "iplookup", "geoip"], prefixes=["/", "!"]) & ~filters.forwarded, group=-2)
async def ip_lookup_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🌐 Example: <code>/ip 8.8.8.8</code> ya <code>/ip google.com</code>")
        message.stop_propagation()
    target = message.command[1].strip().replace("https://", "").replace("http://", "").split("/")[0]
    st = await message.reply_text(f"🔍 <b>{target}</b> ka IP & Server location scan ho raha hai...")
    try:
        url = f"http://ip-api.com/json/{urllib.parse.quote(target)}?fields=status,message,country,regionName,city,zip,isp,org,as,query"
        loop = asyncio.get_event_loop()
        raw = await loop.run_in_executor(None, lambda: urllib.request.urlopen(url, timeout=8).read().decode("utf-8"))
        d = json.loads(raw)
        if d.get("status") != "success":
            await st.edit_text("❌ Valid IP ya Domain dalein!")
        else:
            await st.edit_text(
                "🌐 <b>「 ʏᴜᴠɪɪ ɪᴘ & ɢᴇᴏ ɪɴᴛᴇʟʟɪɢᴇɴᴄᴇ 」</b>\n"
                "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
                f"🎯 <b>ᴛᴀʀɢᴇᴛ :</b> <code>{target}</code>\n"
                f"📡 <b>ɪᴘ ᴀᴅᴅʀᴇss :</b> <code>{d.get('query')}</code>\n"
                f"🌍 <b>ᴄᴏᴜɴᴛʀʏ :</b> {d.get('country')}\n"
                f"🏙️ <b>ᴄɪᴛʏ / ʀᴇɢɪᴏɴ :</b> {d.get('city')}, {d.get('regionName')}\n"
                f"🏢 <b>ɪsᴘ / ᴏʀɢ :</b> <code>{d.get('isp')}</code>\n"
                f"🔌 <b>ᴀsɴ :</b> <code>{d.get('as')}</code>\n"
                "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>"
            )
    except Exception as e:
        await st.edit_text(f"❌ Scan failed: {e}")
    message.stop_propagation()

@Client.on_message(filters.command(["dns", "host"], prefixes=["/", "!"]) & ~filters.forwarded, group=-2)
async def dns_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🔎 Example: <code>/dns telegram.org</code>")
        message.stop_propagation()
    domain = message.command[1].strip().replace("https://", "").replace("http://", "").split("/")[0]
    try:
        loop = asyncio.get_event_loop()
        ip_addr = await loop.run_in_executor(None, socket.gethostbyname, domain)
        await message.reply_text(f"🔎 <b>ᴅɴs ʀᴇsᴏʟᴠᴇʀ :</b>\n🌐 <b>Domain :</b> <code>{domain}</code>\n📡 <b>Resolved IP :</b> <code>{ip_addr}</code>")
    except Exception:
        await message.reply_text("❌ Domain resolve nahi ho paya!")
    message.stop_propagation()

@Client.on_message(filters.command(["hash", "encrypt"], prefixes=["/", "!"]) & ~filters.forwarded, group=-2)
async def hash_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🔐 Example: <code>/hash Yuvii Thakur</code>")
        message.stop_propagation()
    raw = message.text.split(None, 1)[1].encode("utf-8")
    await message.reply_text(
        "🔐 <b>「 ᴄʀʏᴘᴛᴏ ʜᴀsʜ ɢᴇɴᴇʀᴀᴛᴏʀ 」</b>\n"
                "🎮 <b>4. ʟɪᴠᴇ ɢᴀᴍᴇs, ᴇᴄᴏɴᴏᴍʏ & ᴍᴇᴍᴇ sᴛᴜᴅɪᴏ :</b>\n\n"
        "  • <code>/wordle</code> • <code>/duel [ᴄᴏɪɴs]</code> • <code>/rob</code>\n"
        "    ╰ <i>ʟɪᴠᴇ ᴡᴏʀᴅʟᴇ, 1ᴠ1 ᴀʀᴇɴᴀ ғɪɢʜᴛ & ᴠᴀᴜʟᴛ ʜᴇɪsᴛ</i>\n\n"
        "  • <code>/daily</code> • <code>/bal</code> • <code>/rich</code> • <code>/meme [ᴛᴏᴘ | ʙᴏᴛ]</code>\n"
        "    ╰ <i>ʀᴏʏᴀʟ ᴄᴏɪɴs, ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ & ʜᴅ ᴍᴇᴍᴇ ᴍᴀᴋᴇʀ</i>\n\n" 
                "👑 <b>5. ᴏᴡɴᴇʀ-ᴏɴʟʏ ʀᴏʏᴀʟ ᴄᴏɴᴛʀᴏʟs :</b>\n\n"
        "  • <code>/spam [1-30] [ᴛᴇxᴛ]</code> • <code>/stopspam</code>\n"
        "    ╰ <i>ᴏᴡɴᴇʀ-ᴏɴʟʏ ᴍᴇssᴀɢᴇ ʀᴇᴘᴇᴀᴛᴇʀ & ɪɴsᴛᴀɴᴛ sᴛᴏᴘ</i>\n\n"
        "  • <code>/raid on/off</code> • <code>/purge</code> (ʀᴇᴘʟʏ)\n"
        "    ╰ <i>ɢʀᴏᴜᴘ ʟᴏᴄᴋᴅᴏᴡɴ sʜɪᴇʟᴅ & ʙᴜʟᴋ ᴍᴇssᴀɢᴇ ᴄʟᴇᴀɴᴇʀ</i>\n\n"
        "  • <code>/banprank [@ᴜsᴇʀ]</code>\n"
        "    ╰ <i>ʀᴏʏᴀʟ ᴛᴇʀᴍɪɴᴀʟ sᴛʀɪᴋᴇ sɪᴍᴜʟᴀᴛɪᴏɴ ᴘʀᴀɴᴋ</i>\n\n" 
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
        f"🔹 <b>ᴍᴅ5 :</b>\n<code>{hashlib.md5(raw).hexdigest()}</code>\n\n"
        f"🔸 <b>sʜᴀ-256 :</b>\n<code>{hashlib.sha256(raw).hexdigest()}</code>"
    )
    message.stop_propagation()

@Client.on_message(filters.command(["tts", "say", "speak"], prefixes=["/", "!"]) & ~filters.forwarded, group=-2)
async def tts_voice_cmd(client: Client, message: Message):
    txt = message.text.split(None, 1)[1] if len(message.command) > 1 else (message.reply_to_message.text if message.reply_to_message else "")
    if not txt:
        await message.reply_text("🎙️ Example: <code>/tts Namaste Yuvii Boss, sab badhiya hai!</code>")
        message.stop_propagation()
    os.makedirs("downloads", exist_ok=True)
    mp3_path = f"downloads/tts_{message.from_user.id}.mp3"
    tts_url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={urllib.parse.quote(txt[:200])}&tl=hi&client=tw-ob"
    req = urllib.request.Request(tts_url, headers={"User-Agent": "Mozilla/5.0"})
    loop = asyncio.get_event_loop()
    def save_audio():
        with urllib.request.urlopen(req, timeout=8, context=CTX) as r, open(mp3_path, "wb") as f:
            f.write(r.read())
    await loop.run_in_executor(None, save_audio)
    await message.reply_voice(mp3_path, caption=f"🎙️ <i>{txt[:80]}</i>")
    if os.path.exists(mp3_path):
        os.remove(mp3_path)
    message.stop_propagation()

@Client.on_message(filters.command(["sys", "server", "status"], prefixes=["/", "!"]) & ~filters.forwarded, group=-2)
async def sys_dashboard_cmd(client: Client, message: Message):
    t0 = time.time()
    m = await message.reply_text("⚙️ <i>Scanning system telemetry...</i>")
    ping_ms = round((time.time() - t0) * 1000, 1)
    up = format_uptime(time.time() - BOOT_TIME)
    total, used, free = shutil.disk_usage("/")
    await m.edit_text(
        "🖥️ <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ • sᴏғᴛᴡᴀʀᴇ sᴛᴀᴛᴜs 」</b>\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"⚡ <b>ᴀᴘɪ ʟᴀᴛᴇɴᴄʏ :</b> <code>{ping_ms} ms</code>\n"
        f"⏱️ <b>ʙᴏᴛ ᴜᴘᴛɪᴍᴇ :</b> <code>{up}</code>\n"
        f"🐧 <b>ᴇɴᴠɪʀᴏɴᴍᴇɴᴛ :</b> <code>{platform.system()} ({platform.machine()})</code>\n"
        f"🐍 <b>ᴘʏᴛʜᴏɴ ʀᴜɴᴛɪᴍᴇ :</b> <code>v{platform.python_version()}</code>\n"
        f"💾 <b>ᴅɪsᴋ ᴜsᴀɢᴇ :</b> <code>{used // (2**30)} GB / {total // (2**30)} GB</code>\n"
        f"🛡️ <b>sᴇᴄᴜʀɪᴛʏ :</b> <code>ᴀᴄᴛɪᴠᴇ • ɢʀᴏᴜɴᴅᴇᴅ ᴀɪ 2026</code>\n\n"
        "👑 <i>ᴘᴏᴡᴇʀᴇᴅ ʙʏ ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ (@THAKUR_YUVII)</i>"
    )
    message.stop_propagation()

@Client.on_message(filters.command("ping", prefixes=["/", "!"]) & ~filters.forwarded, group=-2)
async def ping_cmd(client: Client, message: Message):
    t0 = time.time()
    m = await message.reply_text("⚡ <i>Pinging...</i>")
    ms = round((time.time() - t0) * 1000, 1)
    up = format_uptime(time.time() - BOOT_TIME)
    await m.edit_text(f"🚀 <b>ᴘᴏɴɢ!</b> <code>{ms} ms</code>\n⏱️ <b>ᴜᴘᴛɪᴍᴇ :</b> <code>{up}</code>\n👑 <b>ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ᴠɪᴘ ᴇɴɢɪɴᴇ</b>")
    message.stop_propagation()

@Client.on_message(filters.command(["short", "tinyurl"], prefixes=["/", "!"]) & ~filters.forwarded, group=-2)
async def short_url_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🔗 Example: <code>/short https://t.me/+2gBx8WQed8o3MTlk</code>")
        message.stop_propagation()
    long_url = message.command[1].strip()
    if not long_url.startswith(("http://", "https://")):
        long_url = "https://" + long_url
    try:
        api = f"https://tinyurl.com/api-create.php?url={urllib.parse.quote(long_url)}"
        loop = asyncio.get_event_loop()
        short = await loop.run_in_executor(None, lambda: urllib.request.urlopen(api, timeout=8, context=CTX).read().decode("utf-8"))
        await message.reply_text(f"🔗 <b>sʜᴏʀᴛ ʟɪɴᴋ ʀᴇᴀᴅʏ :</b>\n<code>{short}</code>", disable_web_page_preview=True)
    except Exception:
        await message.reply_text("❌ Invalid URL!")
    message.stop_propagation()

@Client.on_message(filters.command(["pass", "password", "genpass"], prefixes=["/", "!"]) & ~filters.forwarded, group=-2)
async def gen_pass_cmd(client: Client, message: Message):
    length = max(8, min(32, int(message.command[1]))) if (len(message.command) > 1 and message.command[1].isdigit()) else 14
    pwd = "".join(secrets.choice(string.ascii_letters + string.digits + "@#$%&*!") for _ in range(length))
    await message.reply_text(f"🔐 <b>sᴛʀᴏɴɢ ᴘᴀssᴡᴏʀᴅ ({length} chars) :</b>\n<tg-spoiler><code>{pwd}</code></tg-spoiler>")
    message.stop_propagation()

@Client.on_message(filters.command(["b64", "base64"], prefixes=["/", "!"]) & ~filters.forwarded, group=-2)
async def b64_cmd(client: Client, message: Message):
    if len(message.command) < 3 or message.command[1].lower() not in ["encode", "decode", "enc", "dec"]:
        await message.reply_text("🧩 Example: <code>/b64 encode Yuvii Thakur</code>")
        message.stop_propagation()
    mode = message.command[1].lower()
    data = message.text.split(None, 2)[2]
    try:
        out = base64.b64encode(data.encode("utf-8")).decode("utf-8") if mode.startswith("enc") else base64.b64decode(data.encode("utf-8")).decode("utf-8")
        await message.reply_text(f"🧩 <b>ʀᴇsᴜʟᴛ :</b>\n<code>{out}</code>")
    except Exception:
        await message.reply_text("❌ Invalid Base64!")
    message.stop_propagation()
