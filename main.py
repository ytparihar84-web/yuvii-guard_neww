import os, threading
from http.server import HTTPServer, BaseHTTPRequestHandler

class _PingHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Yuvii Thakur Bot Online!")
    def log_message(self, *args):
        pass

def _start_keepalive():
    port = int(os.environ.get("PORT", 7860))
    HTTPServer(("0.0.0.0", port), _PingHandler).serve_forever()

threading.Thread(target=_start_keepalive, daemon=True).start()

from media_engine import get_mp3_song, get_video_file, search_jiosaavn, CTX
import os
import re
import json
import time
import random
import urllib.request
import urllib.parse
import asyncio
from gtts import gTTS
from pyrogram import Client, filters, enums
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, ChatPermissions, CallbackQuery
from pytgcalls import PyTgCalls, filters as fl
from pytgcalls.types import MediaStream
import yt_dlp

# ================= CONFIGURATION =================
API_ID = 34119031
API_HASH = "325e3d4ffdaccc4318f12deaeb4db563"
BOT_TOKEN = "9095566407:AAGzrir0dge9Z0HpIcRhD2SGBQfRbJRyWk8"
STRING_SESSION = "BQIInXcAij6xEqpetj_qybWc9itLniCAHmWcFj9A9n2ptmovsFw-_KnlOhoSjsTfZvDxXBrQu3qQj3Ix0UWnn2csPBgDAfaTMy67OH2BjL-bAicrdys-FAX2UToaPL7kLiN59URGJ_FV_BmLmvtF1rcsKdOYFRxBv7nl-4nlLfB1X_WDtE0czA4rttvLSmRFZNGRW9-kyTBlWoi8PdP9mOV-nGiithjYtjnSzGnwf6Ei06hUJqp6aviYOOHzvKS3ZPSBWVBBc0tB8nXybl1k0gGrvqsLeTOUmJoyb665_Hh7Y6E8Bg5UxHuQbO7JDZyHoP_TeWPFeJS0WNKrS04Ckwj2tQQ1GAAAAAIl90s0AA"
OWNER_IDS = [8790453568]
OWNER_USER = "@THAKUR_YUVII"

REQUIRED_CHATS = ["@u_p_d_a_ted", "https://t.me/+2gBx8WQed8o3MTlk"]
UPDATES_LINK = "https://t.me/u_p_d_a_ted"
SUPPORT_LINK = "https://t.me/+2gBx8WQed8o3MTlk"
PRIVATE_GROUP_LINK = "https://t.me/+2gBx8WQed8o3MTlk"

MAX_DURATION_SEC = 10800  # 3 Hours
# =================================================

app = Client("GuardMusicBot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN, plugins=dict(root="plugins"))
assistant = Client("MusicAssistant", api_id=API_ID, api_hash=API_HASH, session_string=STRING_SESSION)
call_py = PyTgCalls(assistant)

DB_FILE = "yuvii_db.json"

def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r") as f:
                data = json.load(f)
                for k, v in [("scores", {}), ("couples", {}), ("gbans", []), ("whispers", {})]:
                    data.setdefault(k, v)
                return data
        except:
            pass
    return {"chats": [], "users": [], "settings": {}, "notes": {}, "filters": {}, "rules": {}, "warns": {}, "fsub": {}, "scores": {}, "couples": {}, "gbans": [], "whispers": {}}

def save_db():
    with open(DB_FILE, "w") as f:
        json.dump(DB, f, indent=2)

DB = load_db()
VIP_CACHE = {}
BIO_CACHE = {}

queues = {}
JOINED_CHATS = set()
loop_chats = set()
chat_speeds = {}
chat_fx = {}
ghost_chats = set()
afk_users = {}
flood_tracker = {}
active_games = {}

ABUSE_WORDS = ["bc", "mc", "bkl", "bsdk", "madarchod", "bhenchod", "chutiya", "gandu", "lodu"]
SEARCH_EMOJIS = ["🔎", "🎧", "🎼", "🎹", "🎷", "🎸", "🎻", "🎙️", "📻", "💿", "⚡", "✨", "🔮", "🛸"]
TITLE_ICONS = ["❄", "🥀", "🔥", "💫", "🌟", "💎", "🎶", "🎧", "🥂", "⚡", "🌸", "🪐"]
VIBE_QUOTES = [
    "✨ ғᴇᴇʟ ᴛʜᴇ ʙᴇᴀᴛ • ɴᴏ ʟᴀɢ ʜᴅ sᴛʀᴇᴀᴍ ✨",
    "🎧 ᴘᴜʀᴇ ᴠɪʙᴇs • ᴄʀʏsᴛᴀʟ ᴄʟᴇᴀʀ ᴀᴜᴅɪᴏ 🎧",
    "🔥 ᴘᴏᴡᴇʀᴇᴅ ʙʏ ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ (@THAKUR_YUVII) 🔥",
    "💫 ᴘᴏᴡᴇʀᴇᴅ ʙʏ ʏᴜᴠɪɪ ᴀᴜᴅɪᴏ ᴇɴɢɪɴᴇ 💫"
]

WORD_LIST = [
    ("PYTHON", "A popular programming language"),
    ("TELEGRAM", "The messaging app you are using right now"),
    ("DIAMOND", "Hardest natural gemstone"),
    ("UNIVERSE", "All of space and time"),
    ("THUNDER", "Loud sound after lightning"),
    ("BUTTERFLY", "Colorful flying insect"),
    ("MOUNTAIN", "Very high natural elevation of earth"),
    ("CHOCOLATE", "Sweet brown treat made from cacao"),
    ("FRIENDSHIP", "Bond of mutual affection between people"),
    ("KEYBOARD", "Used to type on a computer or phone")
]

TRUTHS = [
    "ᴀᴘɴᴇ ɢʀᴏᴜᴘ ᴍᴇ sᴀʙsᴇ ᴢʏᴀᴅᴀ ᴋɪsᴋᴏ ᴘᴀsᴀɴᴅ ᴋᴀʀᴛᴇ ʜᴏ? 👀",
    "ᴀᴘɴᴀ ʟᴀsᴛ ɢᴏᴏɢʟᴇ sᴇᴀʀᴄʜ ᴋʏᴀ ᴛʜᴀ? ᴇɪᴍᴀɴᴅᴀʀɪ sᴇ ʙᴀᴛᴀᴏ! 🔍",
    "ᴋʏᴀ ᴀᴀᴘɴᴇ ᴋᴀʙʜɪ ᴋɪsɪ ᴋᴏ ғᴀᴋᴇ ɪᴅ sᴇ ᴍᴇssᴀɢᴇ ᴋɪʏᴀ ʜᴀɪ? 🎭",
    "ᴀᴘɴᴇ ᴄʀᴜsʜ ᴋᴀ ᴘᴇʜʟᴀ ʟᴇᴛᴛᴇʀ ʙᴀᴛᴀᴏ! 💘",
    "ɢʀᴏᴜᴘ ᴍᴇ sᴀʙsᴇ ʙᴀᴅᴀ ɴᴀᴜᴛᴀɴᴋɪ ᴋᴀᴜɴ ʜᴀɪ? 😂"
]

DARES = [
    "ɢʀᴏᴜᴘ ᴍᴇ ᴀᴘɴɪ ᴇᴋ sᴇʟғɪᴇ ʙʜᴇᴊᴏ ʏᴀ 5 ᴍɪɴᴜᴛᴇ ᴋᴇ ʟɪʏᴇ ᴀᴘɴᴀ ɴᴀᴀᴍ 'ᴍᴀɪɴ ᴘᴀɢᴀʟ ʜᴜ' ʀᴀᴋʜᴏ! 🤪",
    "ᴠᴏɪᴄᴇ ɴᴏᴛᴇ ᴍᴇ ᴋᴏɪ ʙʜɪ ʀᴏᴍᴀɴᴛɪᴄ ɢᴀɴᴀ ɢᴀᴀ ᴋᴀʀ ʙʜᴇᴊᴏ! 🎤",
    "ɢʀᴏᴜᴘ ᴋᴇ ᴀᴅᴍɪɴ ᴋᴏ ᴛᴀɢ ᴋᴀʀᴋᴇ 'ɪ ʟᴏᴠᴇ ʏᴏᴜ ʙᴏss' ʟɪᴋʜᴏ! ❤️",
    "ᴀɢʟᴇ 10 ᴍɪɴᴜᴛᴇ ᴛᴀᴋ ʜᴀʀ ᴍᴇssᴀɢᴇ ᴋᴇ ʟᴀsᴛ ᴍᴇ 'ᴍᴇᴏᴡ 🐱' ʟɪᴋʜɴᴀ ʜᴏɢᴀ!"
]

ROASTS = [
    "ᴛᴇʀɪ sʜᴀᴋᴀʟ ᴅᴇᴋʜ ᴋᴀʀ ᴛᴏʜ ᴛᴇʟᴇɢʀᴀᴍ ᴋᴀ sᴇʀᴠᴇʀ ʙʜɪ ʜᴀɴɢ ʜᴏ ᴊᴀᴛᴀ ʜᴀɪ! 😂",
    "ɪᴛɴᴀ ᴅɪᴍᴀɢ ᴋᴀʜᴀɴ sᴇ ʟᴀᴛᴇ ʜᴏ ʙʜᴀɪ? ᴋᴀʙᴀᴅɪ ᴡᴀʟᴇ ʙʜɪ ɪsᴇ ʟᴇɴᴇ sᴇ ᴍᴀɴᴀ ᴋᴀʀ ᴅᴇɴɢᴇ! 💀",
    "ᴛᴜᴍʜᴀʀɪ ʙᴀᴀᴛᴇɪɴ sᴜɴ ᴋᴀʀ ᴍᴇʀᴀ ᴀssɪsᴛᴀɴᴛ ʙʜɪ ᴠᴄ ᴄʜʜᴏᴅ ᴋᴀʀ ʙʜᴀɢɴᴇ ᴋɪ sᴏᴄʜ ʀᴀʜᴀ ʜᴀɪ! 🤣",
    "ʙʜᴀɪ ᴛᴜ ᴛʜᴏᴅᴀ sᴀ ᴋᴀᴍ ʙᴏʟᴀ ᴋᴀʀ, ᴏxʏɢᴇɴ ᴋɪ ᴋᴀᴍɪ ʜᴏ ʀᴀʜɪ ʜᴀɪ ɢʀᴏᴜᴘ ᴍᴇ! 🔥",
    "ᴛᴇʀᴇ ᴊᴀɪsᴇ ʟᴏɢᴏɴ ᴋɪ ᴡᴀᴊᴀʜ sᴇ ʜɪ ᴍᴏʙɪʟᴇ ᴍᴇ 'ᴀɪʀᴘʟᴀɴᴇ ᴍᴏᴅᴇ' ʙᴀɴᴀʏᴀ ɢᴀʏᴀ ʜᴀɪ! ✈️"
]

SFX_PROMPTS = {
    "horn": "Poooo poooo poooooo! Airhorn baj gaya bhai!",
    "laugh": "Ha ha ha ha ha ha! Maza aa gaya!",
    "bruh": "Bruh! Kya kar raha hai bhai tu!",
    "thug": "Thug life baby! Swag se swagat!",
    "bye": "Tata bye bye khatam gaya!"
}

def get_cfg(chat_id):
    cid = str(chat_id)
    if cid not in DB["settings"]:
        DB["settings"][cid] = {
            "autodelete": False, "delay": 60, "antiedit": False,
            "antilink": True, "biolink": True, "antiabuse": True,
            "antiflood": True, "welcome": True, "cleanservice": True
        }
        save_db()
    return DB["settings"][cid]

def track_entity(chat_id=None, user_id=None):
    changed = False
    if chat_id and chat_id < 0 and chat_id not in DB["chats"]:
        DB["chats"].append(chat_id)
        changed = True
    if user_id and user_id not in DB["users"]:
        DB["users"].append(user_id)
        changed = True
    if changed:
        save_db()

def is_owner(user):
    if not user: return False
    if user.id in OWNER_IDS: return True
    if user.username and user.username.lower() == "thakur_yuvii":
        if user.id not in OWNER_IDS:
            OWNER_IDS.append(user.id)
        return True
    return False

async def check_vip_member(user):
    user_id = user.id if hasattr(user, "id") else int(user)
    if hasattr(user, "id") and is_owner(user):
        return True
    if user_id in OWNER_IDS:
        return True
    now = time.time()
    if user_id in VIP_CACHE and now - VIP_CACHE[user_id][1] < 600:
        return VIP_CACHE[user_id][0]
    for chat in REQUIRED_CHATS:
        try:
            mem = await app.get_chat_member(chat, user_id)
            if mem.status in [enums.ChatMemberStatus.BANNED, enums.ChatMemberStatus.LEFT]:
                return False
        except Exception as e:
            if "USER_NOT_PARTICIPANT" in str(e).upper():
                return False
            continue
    VIP_CACHE[user_id] = (True, time.time())
    return True


def make_vip_btn(text, callback_data=None, url=None, style="primary"):
    try:
        if url:
            return InlineKeyboardButton(text=text, url=url, style=style)
        return InlineKeyboardButton(text=text, callback_data=callback_data, style=style)
    except TypeError:
        if url:
            return InlineKeyboardButton(text=text, url=url)
        return InlineKeyboardButton(text=text, callback_data=callback_data)


def send_api_colored_msg(chat_id, text, keyboard_rows, edit_msg_id=None):
    import json, urllib.request, ssl
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    method = "editMessageText" if edit_msg_id else "sendMessage"
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    body = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
        "reply_markup": {"inline_keyboard": keyboard_rows}
    }
    if edit_msg_id:
        body["message_id"] = edit_msg_id
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10, context=ctx) as resp:
        return json.loads(resp.read().decode("utf-8"))

def get_royal_start_data(user_mention, bot_username):
    text = (
        f"ʜᴇʏ {user_mention} ❄\n\n"
        f"๏ ᴛʜɪs ɪs <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ✘ ᴜʟᴛʀᴀ sᴜɪᴛᴇ 👑 」</b> !\n\n"
        f"➻ ᴀ ғᴀsᴛ & ᴘᴏᴡᴇʀғᴜʟ ᴛᴇʟᴇɢʀᴀᴍ ᴠᴄ ᴍᴜsɪᴄ ᴘʟᴀʏᴇʀ, ɢᴀᴍᴇs & ɢʀᴏᴜᴘ ᴘʀᴏᴛᴇᴄᴛᴏʀ ʙᴏᴛ.\n\n"
        f"<code>┌──────────────────────────┐</code>\n"
        f"<code>├★ ᴏᴡɴᴇʀ   :</code> @THAKUR_YUVII\n"
        f"<code>├★ ᴜᴘᴅᴀᴛᴇs :</code> @u_p_d_a_ted\n"
        f"<code>├★ sᴜᴘᴘᴏʀᴛ :</code> <a href='https://t.me/+2gBx8WQed8o3MTlk'>ᴊᴏɪɴ sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ</a>\n"
        f"<code>└──────────────────────────┘</code>\n\n"
        f"๏ ᴄʟɪᴄᴋ ᴏɴ ᴛʜᴇ ʜᴇʟᴘ ʙᴜᴛᴛᴏɴ ᴛᴏ ɢᴇᴛ ɪɴғᴏʀᴍᴀᴛɪᴏɴ ᴀʙᴏᴜᴛ ᴍʏ ᴍᴏᴅᴜʟᴇs ᴀɴᴅ ᴄᴏᴍᴍᴀɴᴅs."
    )
    rows = [
        [{"text": "➕ ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ ➕", "url": f"https://t.me/{bot_username}?startgroup=true", "style": "success"}],
        [
            {"text": "📖 ʜᴇʟᴘ & ᴍᴜsɪᴄ", "callback_data": "help_main", "style": "primary"},
            {"text": "🔥 ᴜʟᴛʀᴀ ᴠɪᴘ (ʜᴇʟᴘ 2)", "callback_data": "help_2", "style": "danger"}
        ],
        [
            {"text": "🎓 ʜᴇʟᴘ 3 • sᴛᴜᴅʏ & ᴀɪ", "callback_data": "open_help3_inline", "style": "success"},
            {"text": "🛠️ ʜᴇʟᴘ 4 • ᴘʀᴏ ᴛᴏᴏʟs", "callback_data": "open_help4_inline", "style": "primary"}
        ],
        [
            {"text": "👑 ᴏᴡɴᴇʀ", "url": "https://t.me/THAKUR_YUVII", "style": "primary"},
            {"text": "💬 sᴜᴘᴘᴏʀᴛ", "url": "https://t.me/+2gBx8WQed8o3MTlk", "style": "success"},
            {"text": "📢 ᴜᴘᴅᴀᴛᴇs", "url": "https://t.me/u_p_d_a_ted", "style": "primary"}
        ]
    ]
    return text, rows

def vip_lock_markup(cb_data="check_vip_btn"):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 ᴊᴏɪɴ ᴜᴘᴅᴀᴛᴇs ᴄʜᴀɴɴᴇʟ", url=UPDATES_LINK)],
        [InlineKeyboardButton("💬 ᴊᴏɪɴ sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ", url=SUPPORT_LINK)],
        [InlineKeyboardButton("🔥 ᴊᴏɪɴ ᴠɪᴘ ᴄʟᴜʙ", url=PRIVATE_GROUP_LINK)],
        [InlineKeyboardButton("✅ ɪ ʜᴀᴠᴇ ᴊᴏɪɴᴇᴅ (ᴜɴʟᴏᴄᴋ)", callback_data=cb_data)]
    ])

def format_duration(seconds):
    if not seconds: return "ʟɪᴠᴇ / ᴜɴᴋɴᴏᴡɴ"
    seconds = int(seconds)
    h, m, s = seconds // 3600, (seconds % 3600) // 60, seconds % 60
    return f"{h}:{m:02d}:{s:02d} ᴍɪɴᴜᴛᴇs" if h > 0 else f"{m:02d}:{s:02d} ᴍɪɴᴜᴛᴇs"

async def is_admin(chat_id, user_id):
    if user_id in OWNER_IDS: return True
    try:
        m = await app.get_chat_member(chat_id, user_id)
        return m.status in [enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.OWNER]
    except: return False

def parse_time(t_str):
    t_str = t_str.lower().strip()
    try:
        if t_str.endswith("s"): val = int(t_str[:-1])
        elif t_str.endswith("m"): val = int(t_str[:-1]) * 60
        elif t_str.endswith("h"): val = int(t_str[:-1]) * 3600
        elif t_str.endswith("d"): val = int(t_str[:-1]) * 86400
        else: val = int(t_str)
        return max(10, min(val, 86400))
    except: return None

async def auto_del_task(chat_id, msg_id, delay):
    await asyncio.sleep(delay)
    try: await app.delete_messages(chat_id, msg_id)
    except: pass

def extract_media(query, video=False):
    if video:
        vpath, title, dur = get_video_file(query)
        return vpath, title, dur
    apath, title, artist, dur = get_mp3_song(query)
    return apath, f"{title} - {artist}", dur

def download_media_file(query, video=False):
    if video:
        vpath, title, dur = get_video_file(query)
        return vpath, title, dur, "YouTube HD"
    else:
        apath, title, artist, dur = get_mp3_song(query)
        return apath, title, dur, artist, info.get("duration", 0), info.get("uploader", "YouTube")

def build_stream(url, is_video, speed=1.0, seek_sec=0, fx="normal"):
    params = []
    if seek_sec > 0:
        params.append(f"-ss {seek_sec}")
    afilters = []
    if speed != 1.0 and not is_video:
        afilters.append(f"atempo={speed}")
    if fx == "bass":
        afilters.append("bass=g=12")
    elif fx == "8d":
        afilters.append("apulsator=hz=0.125")
    elif fx == "nightcore":
        afilters.append("asetrate=44100*1.25,aresample=44100")
    elif fx == "slowed":
        afilters.append("asetrate=44100*0.85,aresample=44100")
    if afilters and not is_video:
        params.append(f"-filter:a {','.join(afilters)}")
    ff_str = " ".join(params) if params else None
    if is_video:
        return MediaStream(url, ffmpeg_parameters=ff_str) if ff_str else MediaStream(url)
    return MediaStream(url, video_flags=MediaStream.Flags.IGNORE, ffmpeg_parameters=ff_str) if ff_str else MediaStream(url, video_flags=MediaStream.Flags.IGNORE)

def player_buttons(speed=1.0):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("⏸️ ᴘᴀᴜsᴇ", callback_data="vc_pause"),
            InlineKeyboardButton("▶️ ʀᴇsᴜᴍᴇ", callback_data="vc_resume"),
            InlineKeyboardButton("⏭️ sᴋɪᴘ", callback_data="vc_skip"),
            InlineKeyboardButton("⏹️ sᴛᴏᴘ", callback_data="vc_stop")
        ],
        [
            InlineKeyboardButton("🐢 0.8x", callback_data="spd_0.8"),
            InlineKeyboardButton("⚡ 1.0x", callback_data="spd_1.0"),
            InlineKeyboardButton("🚀 1.25x", callback_data="spd_1.25"),
            InlineKeyboardButton("🔥 1.5x", callback_data="spd_1.5")
        ],
        [
            InlineKeyboardButton("🎧 8ᴅ", callback_data="fx_8d"),
            InlineKeyboardButton("🔊 ʙᴀss", callback_data="fx_bass"),
            InlineKeyboardButton("🌙 sʟᴏᴡᴇᴅ", callback_data="fx_slowed"),
            InlineKeyboardButton("🎚️ ɴᴏʀᴍᴀʟ", callback_data="fx_normal")
        ],
        [
            InlineKeyboardButton("📜 ʟʏʀɪᴄs", callback_data="vc_lyrics"),
            InlineKeyboardButton("📥 ᴍᴘ3", callback_data="vc_mp3"),
            InlineKeyboardButton("🔁 ʟᴏᴏᴘ", callback_data="vc_loop"),
            InlineKeyboardButton("🗑️ ᴄʟᴏsᴇ", callback_data="vc_close")
        ]
    ])

def format_now_playing(title, dur_str, req_by, is_video=False, speed=1.0, status_tag="sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ", fx="normal"):
    icon1, icon2 = random.sample(TITLE_ICONS, 2)
    quote = random.choice(VIBE_QUOTES)
    mode = "ʜᴅ ᴠɪᴅᴇᴏ ᴠᴄ 🎬" if is_video else f"ʜᴅ ᴀᴜᴅɪᴏ ({speed}x • {fx.upper()})"
    return (
        f"<b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ✘ ᴍᴜsɪᴄ 👑 」</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"➻ <b>{status_tag}</b>\n\n"
        f"{icon1} <b>ᴛɪᴛʟᴇ :</b> {title}\n\n"
        f"⏱ <b>ᴅᴜʀᴀᴛɪᴏɴ :</b> <code>{dur_str}</code>\n\n"
        f"🎚️ <b>ᴍᴏᴅᴇ :</b> <code>{mode}</code>\n\n"
        f"{icon2} <b>ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :</b> {req_by}\n\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n"
        f"<i>{quote}</i>"
    )

def rose_help_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🎵 ᴍᴜsɪᴄ & ғx", callback_data="help_music"),
            InlineKeyboardButton("🎮 ɢᴀᴍᴇs & ᴄᴏᴜᴘʟᴇs", callback_data="help_games"),
            InlineKeyboardButton("👮 ᴀᴅᴍɪɴ", callback_data="help_admin")
        ],
        [
            InlineKeyboardButton("⚠️ ᴡᴀʀɴɪɴɢs", callback_data="help_warns"),
            InlineKeyboardButton("🛡️ ɢᴜᴀʀᴅs", callback_data="help_guards"),
            InlineKeyboardButton("🗑️ ᴀᴜᴛᴏ-ᴅᴇʟ", callback_data="help_autodel")
        ],
        [
            InlineKeyboardButton("📝 ɴᴏᴛᴇs", callback_data="help_notes"),
            InlineKeyboardButton("🤖 ғɪʟᴛᴇʀs", callback_data="help_filters"),
            InlineKeyboardButton("🌊 ᴀɴᴛɪғʟᴏᴏᴅ", callback_data="help_flood")
        ],
        [
            InlineKeyboardButton("🔒 ʟᴏᴄᴋs", callback_data="help_locks"),
            InlineKeyboardButton("🧹 ᴘᴜʀɢᴇs", callback_data="help_purge"),
            InlineKeyboardButton("📢 ғᴏʀᴄᴇ-sᴜʙ", callback_data="help_fsub")
        ],
        [
            InlineKeyboardButton("📜 ʀᴜʟᴇs", callback_data="help_rules"),
            InlineKeyboardButton("💤 ᴀғᴋ & ɪɴғᴏ", callback_data="help_misc"),
            InlineKeyboardButton("🔥 ʜᴇʟᴘ 2 (15 ᴠɪᴘ)", callback_data="open_help2")
        ],
        [
            InlineKeyboardButton("❌ ᴄʟᴏsᴇ ᴍᴇɴᴜ", callback_data="help_close")
        ]
    ])

HELP_TEXTS = {
    "main": (
        "<b>「 ʏᴜᴠɪɪ ✘ ᴍᴜsɪᴄ & ɢᴜᴀʀᴅ ◉ 」</b>\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        "💥 <b>sᴜᴘᴇʀғᴀsᴛ ʟᴀɢ ғʀᴇᴇ ᴘʟᴀʏᴇʀ, ɢᴀᴍᴇs & ɢʀᴏᴜᴘ ᴘʀᴏᴛᴇᴄᴛᴏʀ.</b>\n\n"
        "<code>┌──────────────────────────┐</code>\n"
        f"<code>├★ ᴏᴡɴᴇʀ   : {OWNER_USER}</code>\n"
        "<code>├★ ᴜᴘᴅᴀᴛᴇs : @u_p_d_a_ted</code>\n"
        "<code>├★ sᴜᴘᴘᴏʀᴛ : <a href='https://t.me/+2gBx8WQed8o3MTlk'>ᴊᴏɪɴ sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ</a></code>\n"
        "<code>└──────────────────────────┘</code>\n\n"
        "🔥 <b>15 ᴜʟᴛʀᴀ ᴠɪᴘ ғᴇᴀᴛᴜʀᴇs :</b> ᴛʏᴘᴇ <code>/help2</code>\n\n"
        "⚙️ <b>ᴘʀᴇғɪxᴇs :</b> <code>/ !</code>"
    ),
    "music": (
        "<b>🎵 ᴠᴏɪᴄᴇ ᴄʜᴀᴛ ᴍᴜsɪᴄ & ᴠɪᴅᴇᴏ:</b>\n\n"
        "➻ <code>/yplay [song]</code> : ᴘʟᴀʏ ʜᴅ ᴀᴜᴅɪᴏ (ᴜᴘ ᴛᴏ 3 ʜʀs)\n\n"
        "➻ <code>/vplay [song]</code> : ᴘʟᴀʏ ʜᴅ ᴠɪᴅᴇᴏ ɪɴ ᴠᴄ\n\n"
        "➻ <code>/speed 0.8 / 1.0 / 1.25 / 1.5</code> : ᴄʜᴀɴɢᴇ sᴏɴɢ sᴘᴇᴇᴅ\n\n"
        "➻ <code>/dl [song]</code> : ᴅᴏᴡɴʟᴏᴀᴅ ᴍᴘ3 ɪɴ ᴄʜᴀᴛ\n\n"
        "➻ <code>/lyrics [song]</code> : ɢᴇᴛ ғᴜʟʟ sᴏɴɢ ʟʏʀɪᴄs\n\n"
        "➻ <code>/pause</code> | <code>/resume</code> | <code>/skip</code> | <code>/stop</code>"
    ),
    "games": (
        "<b>🎮 ʙᴀᴋᴀ ᴄᴏᴜᴘʟᴇs & ɢʀᴏᴜᴘ ɢᴀᴍᴇs:</b>\n\n"
        "💑 <code>/couples</code> : ɢʀᴏᴜᴘ ᴋᴇ 2 ʀᴀɴᴅᴏᴍ ᴍᴇᴍʙᴇʀs ᴋɪ ᴊᴏᴅɪ!\n\n"
        "🔤 <code>/word</code> : ɢᴜᴇss ᴛʜᴇ sᴄʀᴀᴍʙʟᴇᴅ ᴡᴏʀᴅ ɢᴀᴍᴇ!\n\n"
        "🧮 <code>/quiz</code> : ғᴀsᴛ ᴍᴀᴛʜ ǫᴜɪᴢ ᴄʜᴀʟʟᴇɴɢᴇ!\n\n"
        "🔥 <code>/truth</code> | <code>/dare</code> : ᴛʀᴜᴛʜ & ᴅᴀʀᴇ ɢᴀᴍᴇ\n\n"
        "🎲 <code>/dice</code> | <code>/dart</code> | <code>/bowl</code> | <code>/football</code>\n\n"
        "🏆 <code>/top</code> : ɢʀᴏᴜᴘ ɢᴀᴍᴇ ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ"
    ),
    "admin": "<b>👮 ᴀᴅᴍɪɴ:</b>\n\n➻ <code>/ban</code> | <code>/unban</code> | <code>/mute</code> | <code>/unmute</code> | <code>/kick</code> | <code>/pin</code>",
    "flood": "<b>🌊 ᴀɴᴛɪғʟᴏᴏᴅ:</b>\n\n➻ <code>/antiflood on/off</code>",
    "warns": "<b>⚠️ ᴡᴀʀɴɪɴɢs:</b>\n\n➻ <code>/warn</code> | <code>/unwarn</code> | <code>/warns</code>",
    "guards": (
        "<b>🛡️ ɢᴜᴀʀᴅs:</b>\n\n"
        "➻ <code>/biolink on/off</code>\n"
        "➻ <code>/antiedit on/off</code>\n"
        "➻ <code>/antilink on/off</code>\n"
        "➻ <code>/antiabuse on/off</code>"
    ),
    "autodel": "<b>🗑️ ᴀᴜᴛᴏ-ᴅᴇʟᴇᴛᴇ:</b>\n\n➻ <code>/autodelete enable/disable</code>\n➻ <code>/setdelay 10s/5m/2h</code>",
    "notes": "<b>📝 ɴᴏᴛᴇs:</b>\n\n➻ <code>/save [name]</code> | <code>#[name]</code> | <code>/notes</code> | <code>/clear</code>",
    "filters": "<b>🤖 ғɪʟᴛᴇʀs:</b>\n\n➻ <code>/filter [word]</code> | <code>/filters</code> | <code>/stopfilter</code>",
    "locks": "<b>🔒 ʟᴏᴄᴋs:</b>\n\n➻ <code>/lock all</code> | <code>/unlock all</code>",
    "purge": "<b>🧹 ᴘᴜʀɢᴇs:</b>\n\n➻ <code>/purge</code> | <code>/del</code>",
    "fsub": "<b>📢 ғᴏʀᴄᴇ sᴜʙsᴄʀɪʙᴇ:</b>\n\n➻ <code>/fsub @channel</code> | <code>/fsub off</code>",
    "rules": "<b>📜 ʀᴜʟᴇs:</b>\n\n➻ <code>/setrules [text]</code> | <code>/rules</code>",
    "misc": "<b>💤 ᴀғᴋ & ɪɴғᴏ:</b>\n\n➻ <code>/afk [reason]</code> | <code>/id</code> | <code>/info</code>"
}

HELP2_TEXT = (
    "<b>🔥「 ʏᴜᴠɪɪ ✘ ᴜʟᴛʀᴀ ᴠɪᴘ (15 ᴘᴏᴡᴇʀ ғᴇᴀᴛᴜʀᴇs) 」🔥</b>\n"
    "<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
    "🎨 <b>1. ᴀɪ ᴀʀᴛ & ɪᴍᴀɢᴇ ɢᴇɴᴇʀᴀᴛᴏʀ :</b>\n"
    "➻ <code>/imagine [prompt]</code> — ᴋᴏɪ ʙʜɪ ɪᴍᴀɢᴇ ʙᴀɴᴀʏᴇɪɴ (ᴇ.ɢ. <code>/imagine cyberpunk lion</code>)\n\n"
    "🤫 <b>2. sᴇᴄʀᴇᴛ ᴡʜɪsᴘᴇʀ (ᴘʀɪᴠᴀᴛᴇ ᴍsɢ ɪɴ ɢʀᴏᴜᴘ) :</b>\n"
    "➻ <code>/whisper @user [msg]</code> — sɪʀғ ᴜs ᴜsᴇʀ ᴋᴏ ᴍsɢ ᴅɪᴋʜᴇɢᴀ, ʙᴀᴀᴋɪ ɢʀᴏᴜᴘ ᴋᴏ ɴᴀʜɪ!\n\n"
    "🎛️ <b>3. ʟɪᴠᴇ ᴠᴄ sᴏᴜɴᴅʙᴏᴀʀᴅ (ᴘʀᴀɴᴋ sғx) :</b>\n"
    "➻ <code>/sfx horn / laugh / bruh / thug / bye</code> — ᴠᴄ ᴍᴇ ғᴜɴɴʏ sᴏᴜɴᴅ ʙᴀᴊᴀʏᴇɪɴ!\n\n"
    "🎧 <b>4. sᴛᴜᴅɪᴏ ᴀᴜᴅɪᴏ ᴇғғᴇᴄᴛs (8ᴅ / ʙᴀss / sʟᴏᴡᴇᴅ) :</b>\n"
    "➻ <code>/fx 8d / bass / slowed / nightcore / normal</code> — ᴄʜᴀʟᴛᴇ ɢᴀᴀɴᴇ ᴋᴀ ᴍᴏᴅᴇ ʙᴀᴅʟᴇɪɴ!\n\n"
    "💻 <b>5. ʟɪᴠᴇ ʜᴀᴄᴋᴇʀ ᴛᴇʀᴍɪɴᴀʟ ᴘʀᴀɴᴋ :</b>\n"
    "➻ <code>/hack</code> (ʀᴇᴘʟʏ) — ᴅᴏsᴛ ᴋᴀ ᴘʜᴏɴᴇ ʜᴀᴄᴋ ʜᴏɴᴇ ᴋᴀ ʟɪᴠᴇ ᴀɴɪᴍᴀᴛɪᴏɴ!\n\n"
    "📥 <b>6. ɪɴsᴛᴀɢʀᴀᴍ & ʀᴇᴇʟs ᴅᴏᴡɴʟᴏᴀᴅᴇʀ :</b>\n"
    "➻ <code>/insta [reel_link]</code> — ʙɪɴᴀ ᴡᴀᴛᴇʀᴍᴀʀᴋ ʜᴅ ʀᴇᴇʟ ᴅᴏᴡɴʟᴏᴀᴅ!\n\n"
    "🏷️ <b>7. ᴄᴜsᴛᴏᴍ ᴠɪᴘ ᴀᴅᴍɪɴ ᴛᴀɢ :</b>\n"
    "➻ <code>/settag [title]</code> — ɢʀᴏᴜᴘ ᴍᴇ ᴀᴘɴᴀ ᴄᴜsᴛᴏᴍ ᴛɪᴛʟᴇ ʟᴀɢᴀʏᴇɪɴ!\n\n"
    "💍 <b>8. ᴍᴀʀʀɪᴀɢᴇ & ʟᴏᴠᴇ ᴄᴇʀᴛɪғɪᴄᴀᴛᴇ :</b>\n"
    "➻ <code>/marry</code> | <code>/ship</code> (ʀᴇᴘʟʏ) — ᴘʀᴏᴘᴏsᴇ & ʟᴏᴠᴇ ᴍᴇᴛᴇʀ!\n\n"
    "🎙️ <b>9. ᴀɪ ᴠᴏɪᴄᴇ sᴘᴇᴀᴋᴇʀ ɪɴ ᴠᴄ :</b>\n"
    "➻ <code>/tts [text]</code> — ᴀssɪsᴛᴀɴᴛ ᴠᴄ ᴍᴇ ᴀᴀᴘᴋᴀ ᴍsɢ ʙᴏʟᴇɢᴀ!\n\n"
    "👻 <b>10. ɢʜᴏsᴛ ᴍᴏᴅᴇ (ᴀᴜᴛᴏ-ᴠᴀɴɪsʜ 15s) :</b>\n"
    "➻ <code>/ghost on/off</code> — sᴇᴄʀᴇᴛ ᴄʜᴀᴛ ᴍᴏᴅᴇ!\n\n"
    "🎭 <b>11. ɪᴅᴇɴᴛɪᴛʏ ᴄʟᴏɴᴇ / ᴍɪᴍɪᴄ :</b>\n"
    "➻ <code>/clone [text]</code> (ʀᴇᴘʟʏ) — ᴋɪsɪ ʙʜɪ ᴜsᴇʀ ᴋᴇ ɴᴀᴀᴍ sᴇ ᴍsɢ ʙʜᴇᴊᴇɪɴ!\n\n"
    "💀 <b>12. sᴀᴠᴀɢᴇ ʜɪɴɢʟɪsʜ ʀᴏᴀsᴛ :</b>\n"
    "➻ <code>/roast</code> (ʀᴇᴘʟʏ) — ᴅᴏsᴛᴏɴ ᴋɪ ᴋʜᴀᴛᴀʀɴᴀᴋ ʙᴇɪᴢᴢᴀᴛɪ!\n\n"
    "🎬 <b>13. ʜᴅ ʏᴏᴜᴛᴜʙᴇ ᴠɪᴅᴇᴏ ᴅᴏᴡɴʟᴏᴀᴅᴇʀ :</b>\n"
    "➻ <code>/ytmp4 [song]</code> — ʜᴅ ᴠɪᴅᴇᴏ ᴄʜᴀᴛ ᴍᴇ ᴅᴏᴡɴʟᴏᴀᴅ!\n\n"
    "🔤 <b>14. ʀᴏʏᴀʟ ғᴏɴᴛ ɢᴇɴᴇʀᴀᴛᴏʀ :</b>\n"
    "➻ <code>/font [text]</code> — 5 sᴛʏʟɪsʜ ғᴏɴᴛs ᴍᴇ ɴᴀᴀᴍ ʙᴀɴᴀʏᴇɪɴ!\n\n"
    "👑 <b>15. ᴏᴡɴᴇʀ sᴜᴘᴇʀᴘᴏᴡᴇʀs :</b>\n"
    "➻ <code>/gcast</code> | <code>/stats</code> | <code>/gban</code> | <code>/ungban</code>"
)

async def ensure_assistant_joined(chat_id):
    if chat_id in JOINED_CHATS: JOINED_CHATS.add(chat_id); return True, "OK"
    ass_me = await assistant.get_me()
    try:
        member = await app.get_chat_member(chat_id, ass_me.id)
        if member.status not in [enums.ChatMemberStatus.BANNED, enums.ChatMemberStatus.LEFT]:
            JOINED_CHATS.add(chat_id); return True, "OK"
    except:
        pass
    try:
        try: await app.unban_chat_member(chat_id, ass_me.id)
        except: pass
        link_obj = await app.create_chat_invite_link(chat_id, member_limit=1)
        await assistant.join_chat(link_obj.invite_link)
        await asyncio.sleep(1.5)
        JOINED_CHATS.add(chat_id); return True, "Joined"
    except Exception as e:
        # Check if assistant can already see the chat
        try:
            await assistant.get_chat(chat_id)
            return True, "Already Member"
        except:
            return False, str(e)

# ================= START, HELP & LOCKED HELP2 =================
@app.on_message(filters.command(["old_disabled_start", "help"], prefixes=["/", "!"]))
async def start_help_cmd(_, message: Message):
    if message.from_user:
        is_owner(message.from_user)
    track_entity(message.chat.id, message.from_user.id if message.from_user else None)
    me = await app.get_me()
    cmd = message.command[0].lower()
    user_mention = message.from_user.mention if message.from_user else "User"

    if cmd == "start" and message.chat.type == enums.ChatType.PRIVATE:
        start_text = (
            f"<b>ʜᴇʏ {user_mention} ❄</b>\n\n"
            "<b>๏ ᴛʜɪs ɪs 「 ʏᴜᴠɪɪ ✘ ᴍᴜsɪᴄ & ɢᴜᴀʀᴅ ◉ 」 !</b>\n\n"
            "<b>➻ ᴀ ғᴀsᴛ & ᴘᴏᴡᴇʀғᴜʟ ᴛᴇʟᴇɢʀᴀᴍ ᴠᴄ ᴍᴜsɪᴄ ᴘʟᴀʏᴇʀ, ɢᴀᴍᴇs & ɢʀᴏᴜᴘ ᴘʀᴏᴛᴇᴄᴛᴏʀ ʙᴏᴛ.</b>\n\n"
            "<code>┌──────────────────────────┐</code>\n"
            f"<code>├★ ᴏᴡɴᴇʀ   : {OWNER_USER}</code>\n"
            "<code>├★ ᴜᴘᴅᴀᴛᴇs : @u_p_d_a_ted</code>\n"
            "<code>├★ sᴜᴘᴘᴏʀᴛ : <a href='https://t.me/+2gBx8WQed8o3MTlk'>ᴊᴏɪɴ sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ</a></code>\n"
            "<code>└──────────────────────────┘</code>\n\n"
            "<b>🎓 <b>sᴛᴜᴅʏ & ᴇxᴀᴍ sᴜɪᴛᴇ :</b>\n➻ <code>/cquiz</code> (Live Quiz 1-50) • <code>/notes</code> • <code>/ytsum</code> (YT Summary)\n➻ <code>/gk</code> • <code>/formula</code> • <code>/flash</code> • <code>/solve</code> • <code>/pyq</code> • <code>/diff</code>\n➻ <code>/vocab</code> • <code>/define</code> • <code>/essay</code> • <code>/timer</code>\n\n⚡ <b>ʟɪᴠᴇ ᴀɪ, ᴀᴅᴍɪɴ & ᴛᴏᴏʟs :</b>\n➻ <code>/ask</code> • <code>/news</code> • <code>/weather</code> • <code>/tr</code> • <code>/qr</code> • <code>/calc</code>\n➻ <code>/tagall</code> • <code>/poll</code> • <code>/afk</code> • <code>/roast</code> • <code>/help3</code> (Full Guide)\n\n๏ ᴄʟɪᴄᴋ ᴏɴ ᴛʜᴇ ʜᴇʟᴘ ʙᴜᴛᴛᴏɴ ᴛᴏ ɢᴇᴛ ɪɴғᴏʀᴍᴀᴛɪᴏɴ ᴀʙᴏᴜᴛ ᴍʏ ᴍᴏᴅᴜʟᴇs ᴀɴᴅ ᴄᴏᴍᴍᴀɴᴅs.</b>"
        )
        btn = InlineKeyboardMarkup([
            [InlineKeyboardButton("➕ ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ", url=f"https://t.me/{me.username}?startgroup=true")],
            [
                InlineKeyboardButton("💬 sᴜᴘᴘᴏʀᴛ", url=SUPPORT_LINK),
                InlineKeyboardButton("👑 ᴏᴡɴᴇʀ", url="https://t.me/THAKUR_YUVII")
            ],
            [
                InlineKeyboardButton("📚 ʜᴇʟᴘ ᴍᴇɴᴜ", callback_data="help_main"),
                InlineKeyboardButton("🔥 ʜᴇʟᴘ 2 (15 ᴠɪᴘ)", callback_data="open_help2")
            ]
        ])
        await message.reply_text(start_text, reply_markup=btn)
    else:
        await message.reply_text(HELP_TEXTS["main"], reply_markup=rose_help_keyboard())

@app.on_message(filters.command("help2", prefixes=["/", "!"]))
async def help2_cmd(_, message: Message):
    if not message.from_user: return
    if not await check_vip_member(message.from_user):
        return await message.reply_text(
            "🔐 <b>sᴇᴄᴜʀɪᴛʏ ᴀʟᴇʀᴛ : ʜᴇʟᴘ 2 ɪs ʟᴏᴄᴋᴇᴅ!</b>\n\n"
            "<b>⚠️ ᴊᴀʙ ᴛᴀᴋ ᴀᴀᴘ ɴɪᴄʜᴇ ᴅɪʏᴇ ɢᴀʏᴇ ᴄʜᴀɴɴᴇʟ ᴀᴜʀ ɢʀᴏᴜᴘs ᴊᴏɪɴ ɴᴀʜɪ ᴋᴀʀᴇɴɢᴇ, ʜᴇʟᴘ 2 ɴᴀʜɪ ᴋʜᴜʟᴇɢᴀ!</b>",
            reply_markup=vip_lock_markup("unlock_help2")
        )
    await message.reply_text(HELP2_TEXT)

@app.on_callback_query(filters.regex("^(open_help2|unlock_help2|check_vip_btn)$"))
async def vip_gate_cb(_, query: CallbackQuery):
    if await check_vip_member(query.from_user):
        if query.data in ["open_help2", "unlock_help2"]:
            back = InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ ʜᴇʟᴘ", callback_data="help_main")]])
            await query.message.edit_text(HELP2_TEXT, reply_markup=back)
        else:
            await query.message.edit_text("🎉 <b>ᴠɪᴘ ᴀᴄᴄᴇss ᴜɴʟᴏᴄᴋᴇᴅ!</b>\n\nᴀʙ ᴀᴀᴘ <code>/help2</code> ᴀᴜʀ sᴀʙʜɪ 15 ᴠɪᴘ ᴄᴏᴍᴍᴀɴᴅs ᴜsᴇ ᴋᴀʀ sᴀᴋᴛᴇ ʜᴀɪɴ! 🔥")
    else:
        if query.data == "open_help2":
            await query.message.edit_text(
                "🔐 <b>sᴇᴄᴜʀɪᴛʏ ᴀʟᴇʀᴛ : ʜᴇʟᴘ 2 ɪs ʟᴏᴄᴋᴇᴅ!</b>\n\n"
                "<b>⚠️ ᴊᴀʙ ᴛᴀᴋ ᴀᴀᴘ ɴɪᴄʜᴇ ᴅɪʏᴇ ɢᴀʏᴇ ᴄʜᴀɴɴᴇʟ ᴀᴜʀ ɢʀᴏᴜᴘs ᴊᴏɪɴ ɴᴀʜɪ ᴋᴀʀᴇɴɢᴇ, ʜᴇʟᴘ 2 ɴᴀʜɪ ᴋʜᴜʟᴇɢᴀ!</b>",
                reply_markup=vip_lock_markup("unlock_help2")
            )
        else:
            await query.answer("❌ Security Check Failed! Pehle dono Channel aur Group join karein!", show_alert=True)

@app.on_callback_query(filters.regex("^help_"))
async def help_menu_cb(_, query: CallbackQuery):
    sec = query.data.split("_", 1)[1]
    if sec == "close":
        return await query.message.delete()
    if sec == "main":
        return await query.message.edit_text(HELP_TEXTS["main"], reply_markup=rose_help_keyboard())
    if sec in HELP_TEXTS:
        back_btn = InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴇɴᴜ", callback_data="help_main")]])
        await query.message.edit_text(HELP_TEXTS[sec], reply_markup=back_btn)

# ================= NEW HELP 2 ULTRA VIP COMMANDS =================
# 1. /imagine - AI Image Generator
@app.on_message(filters.command("imagine", prefixes=["/", "!"]))
async def imagine_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    if len(message.command) < 2:
        return await message.reply_text("Use: <code>/imagine royal lion with golden crown</code>")
    prompt = message.text.split(None, 1)[1]
    msg = await message.reply_text("🎨 <b>ɢᴇɴᴇʀᴀᴛɪɴɢ ᴀɪ ᴀʀᴛᴡᴏʀᴋ...</b>")
    try:
        img_url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?width=1024&height=1024&nologo=true"
        img_path = f"downloads/ai_{random.randint(1000,9999)}.jpg"
        req = urllib.request.Request(img_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20, context=CTX) as resp, open(img_path, "wb") as out:
            out.write(resp.read())
        await message.reply_photo(
            photo=img_path,
            caption=f"🎨 <b>ᴀɪ ɢᴇɴᴇʀᴀᴛᴇᴅ ᴀʀᴛ</b>\n\n✨ <b>ᴘʀᴏᴍᴘᴛ :</b> <code>{prompt}</code>\n🥀 <b>ʙʏ :</b> {message.from_user.mention}"
        )
        await msg.delete()
        if os.path.exists(img_path): os.remove(img_path)
    except Exception as e:
        await msg.edit_text(f"❌ Error: <code>{e}</code>")

# 2. /whisper - Secret Whisper in Group
@app.on_message(filters.command("whisper", prefixes=["/", "!"]) & filters.group)
async def whisper_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    if len(message.command) < 3:
        return await message.reply_text("Use: <code>/whisper @username Secret message</code>")
    target_user = message.command[1].lstrip("@").lower()
    secret_msg = message.text.split(None, 2)[2]
    wid = str(random.randint(10000, 99999))
    DB["whispers"][wid] = {"to": target_user, "from": message.from_user.id, "msg": secret_msg}
    save_db()
    try: await message.delete()
    except: pass
    btn = InlineKeyboardMarkup([[InlineKeyboardButton("🤫 ʀᴇᴀᴅ sᴇᴄʀᴇᴛ ᴡʜɪsᴘᴇʀ", callback_data=f"wsp_{wid}")]])
    await app.send_message(
        message.chat.id,
        f"🔐 <b>sᴇᴄʀᴇᴛ ᴡʜɪsᴘᴇʀ ғᴏʀ @{target_user}</b>\n\n<i>sɪʀғ @{target_user} ʜɪ ɪs ᴍᴇssᴀɢᴇ ᴋᴏ ᴋʜᴏʟ ᴋᴀʀ ᴘᴀᴅʜ sᴀᴋᴛᴇ ʜᴀɪɴ!</i>",
        reply_markup=btn
    )

@app.on_callback_query(filters.regex("^wsp_"))
async def whisper_cb(_, query: CallbackQuery):
    wid = query.data.split("_")[1]
    data = DB["whispers"].get(wid)
    if not data:
        return await query.answer("❌ Whisper expired!", show_alert=True)
    uname = (query.from_user.username or "").lower()
    if uname == data["to"] or query.from_user.id == data["from"] or is_owner(query.from_user):
        await query.answer(f"🤫 Secret: {data['msg']}", show_alert=True)
    else:
        await query.answer("🚫 Ye secret whisper aapke liye nahi hai!", show_alert=True)

# 3. /sfx - Live VC Soundboard
@app.on_message(filters.command("sfx", prefixes=["/", "!"]) & filters.group)
async def sfx_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    if len(message.command) < 2 or message.command[1].lower() not in SFX_PROMPTS:
        return await message.reply_text("🎛️ <b>Available SFX:</b> <code>horn</code>, <code>laugh</code>, <code>bruh</code>, <code>thug</code>, <code>bye</code>\nExample: <code>/sfx horn</code>")
    chat_id = message.chat.id
    key = message.command[1].lower()
    ok, _ = await ensure_assistant_joined(chat_id)
    if not ok: return
    try:
        os.makedirs("downloads", exist_ok=True)
        sfx_file = f"downloads/sfx_{key}.mp3"
        gTTS(text=SFX_PROMPTS[key], lang="hi").save(sfx_file)
        await call_py.play(chat_id, MediaStream(sfx_file, video_flags=MediaStream.Flags.IGNORE))
        await message.reply_text(f"🎛️ <b>ᴘʟᴀʏɪɴɢ sᴏᴜɴᴅʙᴏᴀʀᴅ :</b> <code>{key.upper()}</code> 🔊")
    except Exception as e:
        await message.reply_text(f"❌ Pehle Voice Chat on karein! (<code>{e}</code>)")

# 4. /fx - Studio Audio Effects
@app.on_message(filters.command("fx", prefixes=["/", "!"]) & filters.group)
async def fx_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    chat_id = message.chat.id
    if chat_id not in queues or not queues[chat_id] or len(message.command) < 2:
        return await message.reply_text("🎧 Use: <code>/fx 8d</code> | <code>bass</code> | <code>slowed</code> | <code>nightcore</code> | <code>normal</code>")
    mode = message.command[1].lower()
    if mode not in ["8d", "bass", "slowed", "nightcore", "normal"]:
        return await message.reply_text("❌ Modes: <code>8d</code>, <code>bass</code>, <code>slowed</code>, <code>nightcore</code>, <code>normal</code>")
    chat_fx[chat_id] = mode
    spd = chat_speeds.get(chat_id, 1.0)
    url, title, dur_str, req_by, is_video = queues[chat_id][0]
    await call_py.play(chat_id, build_stream(url, is_video, speed=spd, fx=mode))
    await message.reply_text(format_now_playing(title, dur_str, req_by, is_video, spd, f"ᴀᴜᴅɪᴏ ᴇғғᴇᴄᴛ : {mode.upper()}", mode), reply_markup=player_buttons(spd))

# 5. /hack - Live Hacker Terminal Prank
@app.on_message(filters.command("hack", prefixes=["/", "!"]) & filters.group)
async def hack_prank(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    if is_owner(target):
        return await message.reply_text("🛡️ <b>Firewall Active!</b> Owner ka system hack karna impossible hai! 😎")
    m = await message.reply_text(f"💻 <code>Initializing Cyber Attack on {target.first_name}... [10%]</code>")
    steps = [
        f"📡 <code>Bypassing Telegram 2FA & Fetching IP... [35%]</code>",
        f"📂 <code>Extracting Private Chats & Gallery Photos... [68%]</code>",
        f"📤 <code>Uploading Data to DarkWeb Server... [92%]</code>",
        f"✅ <b>ʜᴀᴄᴋ ᴄᴏᴍᴘʟᴇᴛᴇᴅ!</b>\n\n👤 <b>ᴛᴀʀɢᴇᴛ :</b> {target.mention}\n🌐 <b>ɪᴘ :</b> <code>192.168.{random.randint(10,99)}.{random.randint(100,250)}</code>\n🔓 <b>sᴛᴀᴛᴜs :</b> <code>100% COMPROMISED 💀</code>"
    ]
    for st in steps:
        await asyncio.sleep(1.3)
        await m.edit_text(st)

# 6. /insta - Social Reel Downloader
@app.on_message(filters.command("insta", prefixes=["/", "!"]))
async def insta_dl(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    if len(message.command) < 2:
        return await message.reply_text("Use: <code>/insta [Instagram Reel / Shorts Link]</code>")
    link = message.command[1]
    msg = await message.reply_text("📥 <b>ᴅᴏᴡɴʟᴏᴀᴅɪɴɢ ʜᴅ ʀᴇᴇʟ...</b>")
    try:
        loop = asyncio.get_event_loop()
        vid_path, title, dur, _ = await loop.run_in_executor(None, download_media_file, link, True)
        await message.reply_video(video=vid_path, caption=f"💎 <b>ᴠɪᴘ ʀᴇᴇʟ ᴅᴏᴡɴʟᴏᴀᴅᴇʀ</b>\n🥀 <b>ʙʏ :</b> {message.from_user.mention}")
        await msg.delete()
        if os.path.exists(vid_path): os.remove(vid_path)
    except Exception as e:
        await msg.edit_text(f"❌ Link private hai ya download failed: <code>{e}</code>")

# 7. /settag - Custom Admin Title Tag
@app.on_message(filters.command("settag", prefixes=["/", "!"]) & filters.group)
async def settag_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    if len(message.command) < 2:
        return await message.reply_text("Use: <code>/settag VIP KING</code>")
    tag = " ".join(message.command[1:])[:16]
    try:
        await app.set_administrator_title(message.chat.id, message.from_user.id, tag)
        await message.reply_text(f"🏷️ <b>ᴄᴜsᴛᴏᴍ ᴛᴀɢ sᴇᴛ :</b> <code>{tag}</code> ✨")
    except Exception as e:
        await message.reply_text(f"❌ Bot ko 'Add New Admins' permission dein ya aap pehle se admin hon! (<code>{e}</code>)")

# 8. /marry - Marriage Certificate
@app.on_message(filters.command("marry", prefixes=["/", "!"]) & filters.group)
async def marry_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    if not message.reply_to_message:
        return await message.reply_text("Kisi ko reply karke <code>/marry</code> likhein!")
    u1, u2 = message.from_user, message.reply_to_message.from_user
    await message.reply_text(
        f"💍 <b>ᴏғғɪᴄɪᴀʟ ᴍᴀʀʀɪᴀɢᴇ ᴄᴇʀᴛɪғɪᴄᴀᴛᴇ</b> 💍\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"🤵 <b>ɢʀᴏᴏᴍ :</b> {u1.mention}\n"
        f"👰 <b>ʙʀɪᴅᴇ :</b> {u2.mention}\n\n"
        f"📜 <i>ʙʏ ᴛʜᴇ ᴘᴏᴡᴇʀ ᴏғ ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ᴠɪᴘ, ʏᴏᴜ ᴀʀᴇ ɴᴏᴡ ᴏғғɪᴄɪᴀʟʟʏ ᴍᴀʀʀɪᴇᴅ! 🥂🎉</i>"
    )

# 9. /font - Royal Stylish Font Generator
@app.on_message(filters.command("font", prefixes=["/", "!"]))
async def font_gen(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    if len(message.command) < 2:
        return await message.reply_text("Use: <code>/font Yuvii Thakur</code>")
    txt = message.text.split(None, 1)[1]
    sc_map = str.maketrans("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ", "ᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢ")
    bold_map = str.maketrans("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ", "𝗮𝗯𝗰𝗱𝗲𝗳𝗴𝗵𝗶𝗷𝗸𝗹𝗺𝗻𝗼𝗽𝗾𝗿𝘀𝘁𝘂𝘃𝘄𝘅𝘆𝘇𝗔𝗕𝗖𝗗𝗘𝗙𝗚𝗛𝗜𝗝𝗞𝗟𝗠𝗡𝗢𝗣𝗤𝗥𝗦𝗧𝗨𝗩𝗪𝗫𝗬𝗭")
    script_map = str.maketrans("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ", "𝓪𝓫𝓬𝓭𝓮𝓯𝓰𝓱𝓲𝓳𝓴𝓵𝓶𝓷𝓸𝓹𝓺𝓻𝓼𝓽𝓾𝓿𝔀𝔁𝔂𝔃𝓐𝓑𝓒𝓓𝓔𝓕𝓖𝓗𝓘𝓙𝓚𝓛𝓜𝓝𝓞𝓟𝓠𝓡𝓢𝓣𝓤𝓥𝓦𝓧𝓨𝓩")
    await message.reply_text(
        f"🔤 <b>sᴛʏʟɪsʜ ғᴏɴᴛs ғᴏʀ :</b> <code>{txt}</code>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"1️⃣ <code>{txt.translate(sc_map)}</code>\n\n"
        f"2️⃣ <code>{txt.translate(bold_map)}</code>\n\n"
        f"3️⃣ <code>{txt.translate(script_map)}</code>\n\n"
        f"4️⃣ <code>❖ {txt.translate(sc_map)} 𓃭</code>\n\n"
        f"5️⃣ <code>⚡「 {txt.translate(sc_map)} 」⚡</code>"
    )

# 10. /gban & /ungban - Global Ban (Owner)
@app.on_message(filters.command(["gban", "ungban"], prefixes=["/", "!"]))
async def gban_cmd(_, message: Message):
    if not is_owner(message.from_user): return
    if not message.reply_to_message and len(message.command) < 2:
        return await message.reply_text("Reply karke <code>/gban</code> likhein!")
    target_id = message.reply_to_message.from_user.id if message.reply_to_message else int(message.command[1])
    cmd = message.command[0].lower()
    count = 0
    if cmd == "gban":
        if target_id not in DB["gbans"]:
            DB["gbans"].append(target_id)
            save_db()
        for cid in DB["chats"]:
            try:
                await app.ban_chat_member(cid, target_id)
                count += 1
            except: pass
        await message.reply_text(f"🌐 <b>ɢʟᴏʙᴀʟ ʙᴀɴ ᴇxᴇᴄᴜᴛᴇᴅ!</b>\nUser <code>{target_id}</code> banned from <code>{count}</code> groups!")
    else:
        if target_id in DB["gbans"]:
            DB["gbans"].remove(target_id)
            save_db()
        for cid in DB["chats"]:
            try:
                await app.unban_chat_member(cid, target_id)
                count += 1
            except: pass
        await message.reply_text(f"✅ <b>ɢʟᴏʙᴀʟ ᴜɴʙᴀɴ ᴇxᴇᴄᴜᴛᴇᴅ!</b> Unbanned from <code>{count}</code> groups.")

# ================= BAKA STYLE COUPLES & FUN GAMES =================
@app.on_message(filters.command(["couples", "couple"], prefixes=["/", "!"]) & filters.group)
async def random_couples(_, message: Message):
    chat_id = message.chat.id
    members = []
    async for m in app.get_chat_members(chat_id, limit=100):
        if not m.user.is_bot and not m.user.is_deleted:
            members.append(m.user)
    if len(members) < 2:
        return await message.reply_text("❌ Group me kam se kam 2 active members hone chahiye!")
    u1, u2 = random.sample(members, 2)
    perc = random.randint(50, 100)
    cname = u1.first_name[:3] + u2.first_name[-3:]
    await message.reply_text(
        f"<b>💑 ᴄᴏᴜᴘʟᴇ ᴏғ ᴛʜᴇ ᴅᴀʏ 💑</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"✨ {u1.mention}  ❤️  {u2.mention}\n\n"
        f"💞 <b>ᴄᴏᴜᴘʟᴇ ɴᴀᴍᴇ :</b> <code>{cname}</code>\n"
        f"🔥 <b>ʟᴏᴠᴇ ᴍᴀᴛᴄʜ :</b> <code>{perc}%</code>\n\n"
        f"<i>🎉 ᴄᴏɴɢʀᴀᴛᴜʟᴀᴛɪᴏɴs ᴛᴏ ᴛʜᴇ ɴᴇᴡ ʟᴏᴠᴇʙɪʀᴅs! 🥂</i>"
    )

@app.on_message(filters.command("word", prefixes=["/", "!"]) & filters.group)
async def word_game(_, message: Message):
    word, hint = random.choice(WORD_LIST)
    letters = list(word)
    random.shuffle(letters)
    scrambled = " ".join(letters)
    active_games[message.chat.id] = {"type": "word", "answer": word.lower()}
    await message.reply_text(
        f"<b>🔤 ɢᴜᴇss ᴛʜᴇ ᴡᴏʀᴅ ɢᴀᴍᴇ!</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"🧩 <b>sᴄʀᴀᴍʙʟᴇᴅ :</b> <code>{scrambled}</code>\n\n"
        f"💡 <b>ʜɪɴᴛ :</b> <i>{hint}</i>\n\n"
        f"⚡ <i>ᴊᴏ sᴀʙsᴇ ᴘᴇʜʟᴇ sᴀʜɪ ᴡᴏʀᴅ ʟɪᴋʜᴇɢᴀ ᴜsᴇ +10 ᴘᴏɪɴᴛs ᴍɪʟᴇɴɢᴇ!</i>"
    )

@app.on_message(filters.command("quiz", prefixes=["/", "!"]) & filters.group)
async def math_quiz(_, message: Message):
    a, b = random.randint(12, 85), random.randint(7, 45)
    op = random.choice(["+", "-", "*"])
    if op == "+": ans = a + b
    elif op == "-": ans = a - b
    else:
        a, b = random.randint(4, 15), random.randint(3, 12)
        ans = a * b
    active_games[message.chat.id] = {"type": "quiz", "answer": str(ans)}
    await message.reply_text(
        f"<b>🧮 ғᴀsᴛ ᴍᴀᴛʜ ǫᴜɪᴢ!</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"❓ <b>sᴏʟᴠᴇ :</b> <code>{a} {op} {b} = ?</code>\n\n"
        f"⚡ <i>sᴀʙsᴇ ᴘᴇʜʟᴇ sᴀʜɪ ᴀɴsᴡᴇʀ ʟɪᴋʜɴᴇ ᴡᴀʟᴇ ᴋᴏ +10 ᴘᴏɪɴᴛs!</i>"
    )

@app.on_message(filters.command(["truth", "dare"], prefixes=["/", "!"]) & filters.group)
async def truth_dare(_, message: Message):
    cmd = message.command[0].lower()
    target = message.reply_to_message.from_user.mention if message.reply_to_message else message.from_user.mention
    await message.reply_text(f"🤫 <b>ᴛʀᴜᴛʜ ғᴏʀ {target} :</b>\n\n<b>{random.choice(TRUTHS)}</b>" if cmd == "truth" else f"🔥 <b>ᴅᴀʀᴇ ғᴏʀ {target} :</b>\n\n<b>{random.choice(DARES)}</b>")

@app.on_message(filters.command(["dice", "dart", "bowl", "football"], prefixes=["/", "!"]))
async def emoji_games(_, message: Message):
    mapping = {"dice": "🎲", "dart": "🎯", "bowl": "🎳", "football": "⚽"}
    await app.send_dice(message.chat.id, emoji=mapping[message.command[0].lower()])

@app.on_message(filters.command("top", prefixes=["/", "!"]))
async def top_players(_, message: Message):
    if not DB["scores"]:
        return await message.reply_text("🏆 Abhi tak kisi ne koi game nahi jeeta! <code>/word</code> ya <code>/quiz</code> khelein.")
    sorted_scores = sorted(DB["scores"].items(), key=lambda x: x[1]["pts"], reverse=True)[:10]
    txt = "<b>🏆 ɢᴀᴍᴇ ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ (ᴛᴏᴘ 10) 🏆</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
    for idx, (uid, info) in enumerate(sorted_scores, 1):
        txt += f"<b>{idx}.</b> {info['name']} — <code>{info['pts']} pts</code>\n"
    await message.reply_text(txt)

# ================= EXISTING HELP 2 COMMANDS =================
@app.on_message(filters.command("tts", prefixes=["/", "!"]) & filters.group)
async def tts_vc_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    if len(message.command) < 2:
        return await message.reply_text("Use: <code>/tts Hello dosto kaise ho sab</code>")
    chat_id = message.chat.id
    text_to_speak = message.text.split(None, 1)[1]
    msg = await message.reply_text("🎙️ <b>ɢᴇɴᴇʀᴀᴛɪɴɢ ᴀɪ ᴠᴏɪᴄᴇ & ᴊᴏɪɴɪɴɢ ᴠᴄ...</b>")
    ok, _ = await ensure_assistant_joined(chat_id)
    if not ok: return await msg.edit_text("❌ Assistant ko group me invite permission dein!")
    try:
        os.makedirs("downloads", exist_ok=True)
        tts_file = f"downloads/tts_{chat_id}.mp3"
        gTTS(text=text_to_speak, lang="hi").save(tts_file)
        await call_py.play(chat_id, MediaStream(tts_file, video_flags=MediaStream.Flags.IGNORE))
        await msg.edit_text(f"🗣️ <b>ᴀssɪsᴛᴀɴᴛ sᴘᴇᴀᴋɪɴɢ ɪɴ ᴠᴄ :</b>\n\n<i>\"{text_to_speak}\"</i>")
    except Exception as e:
        await msg.edit_text(f"❌ Pehle Group ka Voice Chat on karein! (<code>{e}</code>)")

@app.on_message(filters.command("ghost", prefixes=["/", "!"]) & filters.group)
async def ghost_mode_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    if not await is_admin(message.chat.id, message.from_user.id) or len(message.command) < 2:
        return await message.reply_text("Use: <code>/ghost on</code> ya <code>/ghost off</code>")
    if message.command[1].lower() == "on":
        ghost_chats.add(message.chat.id)
        await message.reply_text("👻 <b>ɢʜᴏsᴛ ᴍᴏᴅᴇ ᴀᴄᴛɪᴠᴀᴛᴇᴅ!</b> Sabhi messages 15s baad gayab ho jayenge!")
    else:
        ghost_chats.discard(message.chat.id)
        await message.reply_text("☀️ <b>ɢʜᴏsᴛ ᴍᴏᴅᴇ ᴅᴇᴀᴄᴛɪᴠᴀᴛᴇᴅ.</b>")

@app.on_message(filters.command("clone", prefixes=["/", "!"]) & filters.group)
async def clone_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    if not message.reply_to_message or len(message.command) < 2:
        return await message.reply_text("Kisi ke message ko reply karke likhein: <code>/clone Main pagal hu</code>")
    target = message.reply_to_message.from_user
    fake_txt = message.text.split(None, 1)[1]
    try: await message.delete()
    except: pass
    await app.send_message(message.chat.id, f"🎭 <b>{target.first_name} :</b>\n\n{fake_txt}")

@app.on_message(filters.command("roast", prefixes=["/", "!"]) & filters.group)
async def roast_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    if is_owner(target): return await message.reply_text("👑 Owner ko roast karne ki himmat kisi me nahi! 😎")
    await message.reply_text(f"🔥 {target.mention}\n\n<b>{random.choice(ROASTS)}</b>")

@app.on_message(filters.command("ship", prefixes=["/", "!"]) & filters.group)
async def ship_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    if not message.reply_to_message:
        return await message.reply_text("Kisi ko reply karke <code>/ship</code> likhein!")
    u1, u2 = message.from_user, message.reply_to_message.from_user
    perc = random.randint(15, 100)
    bar = "❤️" * (perc // 10) + "🖤" * (10 - (perc // 10))
    cname = u1.first_name[:3] + u2.first_name[-3:]
    await message.reply_text(
        f"💘 <b>ʟᴏᴠᴇ ᴄᴏᴍᴘᴀᴛɪʙɪʟɪᴛʏ ᴍᴇᴛᴇʀ</b> 💘\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"👤 {u1.mention}  💞  {u2.mention}\n\n"
        f"🔮 <b>ᴄᴏᴜᴘʟᴇ ɴᴀᴍᴇ :</b> <code>{cname}</code>\n📊 <b>ʟᴏᴠᴇ sᴄᴏʀᴇ :</b> <code>{perc}%</code>\n{bar}"
    )

@app.on_message(filters.command("ytmp4", prefixes=["/", "!"]))
async def ytmp4_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔐 <b>ʜᴇʟᴘ 2 ᴠɪᴘ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup("unlock_help2"))
    if len(message.command) < 2:
        return await message.reply_text("Use: <code>/ytmp4 Hookah Bar</code>")
    query = message.text.split(None, 1)[1]
    msg = await message.reply_text("🎬 <b>ᴅᴏᴡɴʟᴏᴀᴅɪɴɢ ʜᴅ ᴠɪᴅᴇᴏ...</b>")
    try:
        loop = asyncio.get_event_loop()
        vid_path, title, dur, uploader = await loop.run_in_executor(None, download_media_file, query, True)
        await msg.edit_text("📤 <b>ᴜᴘʟᴏᴀᴅɪɴɢ ᴠɪᴅᴇᴏ...</b>")
        await message.reply_video(video=vid_path, duration=dur, caption=f"🎬 <b>ᴠɪᴘ ʜᴅ ᴠɪᴅᴇᴏ</b>\n\n❄ <b>ᴛɪᴛʟᴇ :</b> {title}\n\n🥀 <b>ʙʏ :</b> {message.from_user.mention}")
        await msg.delete()
        if os.path.exists(vid_path): os.remove(vid_path)
    except Exception as e:
        await msg.edit_text(f"❌ Error: <code>{e}</code>")

# ================= OWNER BROADCAST & STATS =================
@app.on_message(filters.command("stats", prefixes=["/", "!"]))
async def stats_cmd(_, message: Message):
    if not is_owner(message.from_user): return
    await message.reply_text(
        "<b>📊 ʙᴏᴛ ʟɪᴠᴇ sᴛᴀᴛɪsᴛɪᴄs:</b>\n\n"
        f"👥 <b>ᴛᴏᴛᴀʟ ᴜsᴇʀs:</b> <code>{len(DB['users'])}</code>\n\n"
        f"💬 <b>ᴛᴏᴛᴀʟ ɢʀᴏᴜᴘs:</b> <code>{len(DB['chats'])}</code>\n\n"
        f"🎵 <b>ᴀᴄᴛɪᴠᴇ ᴠᴄs:</b> <code>{len(queues)}</code>"
    )

@app.on_message(filters.command("gcast", prefixes=["/", "!"]))
async def broadcast_cmd(_, message: Message):
    if not is_owner(message.from_user): return
    if not message.reply_to_message:
        return await message.reply_text("❌ Kisi bhi message/photo ko reply karke <code>/gcast</code> likhein!")
    targets = list(set(DB["chats"] + DB["users"]))
    status = await message.reply_text(f"📡 <b>ʙʀᴏᴀᴅᴄᴀsᴛɪɴɢ ᴛᴏ {len(targets)} ᴄʜᴀᴛs...</b>")
    sent, failed = 0, 0
    for cid in targets:
        try:
            await message.reply_to_message.copy(cid)
            sent += 1
            await asyncio.sleep(0.1)
        except:
            failed += 1
    await status.edit_text(f"✅ <b>ʙʀᴏᴀᴅᴄᴀsᴛ ᴄᴏᴍᴘʟᴇᴛᴇᴅ!</b>\n\n📨 <b>sᴇɴᴛ:</b> <code>{sent}</code> | ❌ <b>ғᴀɪʟᴇᴅ:</b> <code>{failed}</code>")

# ================= MUSIC (/YPLAY, /VPLAY, /DL, /LYRICS, /SPEED) =================
@app.on_message(filters.command("dl", prefixes=["/", "!"]))
async def vip_download_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔒 <b>ᴠɪᴘ ғᴇᴀᴛᴜʀᴇ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup())
    if len(message.command) < 2: return
    query = message.text.split(None, 1)[1]
    msg = await message.reply_text("📥 <b>ғᴇᴛᴄʜɪɴɢ ʜɪɢʜ-ǫᴜᴀʟɪᴛʏ ᴍᴘ3...</b>")
    try:
        loop = asyncio.get_event_loop()
        mp3_path, title, dur, uploader = await loop.run_in_executor(None, download_media_file, query, False)
        await message.reply_audio(audio=mp3_path, title=title, performer=uploader, duration=dur, caption=f"💎 <b>ᴠɪᴘ ᴍᴘ3</b>\n❄ {title}")
        await msg.delete()
        if os.path.exists(mp3_path): os.remove(mp3_path)
    except Exception as e:
        await msg.edit_text(f"❌ Error: <code>{e}</code>")

@app.on_message(filters.command("lyrics", prefixes=["/", "!"]))
async def vip_lyrics_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔒 <b>ᴠɪᴘ ғᴇᴀᴛᴜʀᴇ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup())
    if len(message.command) < 2: return
    song = urllib.parse.quote(message.text.split(None, 1)[1])
    msg = await message.reply_text("📜 <b>ғᴇᴛᴄʜɪɴɢ ʟʏʀɪᴄs...</b>")
    try:
        req = urllib.request.urlopen(f"https://lrclib.net/api/search?q={song}", timeout=8)
        data = json.loads(req.read().decode())
        if not data: return await msg.edit_text("❌ Lyrics nahi mile.")
        await msg.edit_text(f"📜 <b>ʟʏʀɪᴄs : {data[0].get('trackName')}</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n<code>{(data[0].get('plainLyrics') or '')[:3700]}</code>")
    except Exception as e:
        await msg.edit_text(f"❌ Error: <code>{e}</code>")

@app.on_message(filters.command("speed", prefixes=["/", "!"]) & filters.group)
async def speed_cmd(_, message: Message):
    if not await check_vip_member(message.from_user):
        return await message.reply_text("🔒 <b>ᴠɪᴘ ғᴇᴀᴛᴜʀᴇ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup())
    chat_id = message.chat.id
    if chat_id not in queues or not queues[chat_id] or len(message.command) < 2: return
    try:
        spd = float(message.command[1])
        if spd not in [0.8, 1.0, 1.25, 1.5]: return
        chat_speeds[chat_id] = spd
        fx = chat_fx.get(chat_id, "normal")
        url, title, dur_str, req_by, is_video = queues[chat_id][0]
        await call_py.play(chat_id, build_stream(url, is_video, speed=spd, fx=fx))
        await message.reply_text(format_now_playing(title, dur_str, req_by, is_video, spd, f"sᴘᴇᴇᴅ : {spd}x", fx), reply_markup=player_buttons(spd))
    except Exception as e:
        await message.reply_text(f"❌ <code>{e}</code>")

@app.on_message(filters.command(["yplay", "vplay"], prefixes=["/", "!"]) & filters.group)
async def play_media(_, message: Message):
    track_entity(message.chat.id, message.from_user.id)
    is_video = message.command[0].lower() == "vplay"
    if is_video and not await check_vip_member(message.from_user):
        return await message.reply_text("🔒 <b>ᴠɪᴘ ᴠɪᴅᴇᴏ sᴛʀᴇᴀᴍɪɴɢ ʟᴏᴄᴋᴇᴅ!</b>", reply_markup=vip_lock_markup())
    if len(message.command) < 2:
        return await message.reply_text(f"❌ Gane ka naam likhein! Example: <code>/{message.command[0]} Hookah Bar</code>")
    chat_id = message.chat.id
    query = message.text.split(None, 1)[1]
    e1, e2 = random.sample(SEARCH_EMOJIS, 2)
    msg = await message.reply_text(f"{e1} <b>sᴇᴀʀᴄʜɪɴɢ {'ʜᴅ ᴠɪᴅᴇᴏ' if is_video else 'ᴀᴜᴅɪᴏ'} & sʏɴᴄɪɴɢ ᴀssɪsᴛᴀɴᴛ...</b> {e2}")
    ok, info = await ensure_assistant_joined(chat_id)
    if not ok:
        return await msg.edit_text(f"⚠️ <b>ᴀssɪsᴛᴀɴᴛ ᴊᴏɪɴ ᴇʀʀᴏʀ :</b> <code>{info}</code>\n\n💡 <i>Assistant account ko ek baar group me manual add kar dein!</i>")
    try:
        loop = asyncio.get_event_loop()
        url, title, duration = await loop.run_in_executor(None, extract_media, query, is_video)
    except Exception as e:
        return await msg.edit_text(f"❌ <b>ᴛʀᴀᴄᴋ ɴᴀʜɪ ᴍɪʟᴀ:</b> <code>{e}</code>")
    if duration and duration > MAX_DURATION_SEC:
        return await msg.edit_text("❌ <b>ᴍᴀx ᴅᴜʀᴀᴛɪᴏɴ ʟɪᴍɪᴛ ɪs 3 ʜᴏᴜʀs.</b>")
    dur_str = format_duration(duration)
    req_by = message.from_user.mention
    spd = chat_speeds.get(chat_id, 1.0)
    fx = chat_fx.get(chat_id, "normal")

    if chat_id in queues and len(queues[chat_id]) > 0:
        queues[chat_id].append((url, title, dur_str, req_by, is_video))
        await msg.edit_text(format_now_playing(title, dur_str, req_by, is_video, spd, f"ᴀᴅᴅᴇᴅ ᴛᴏ ǫᴜᴇᴜᴇ (#{len(queues[chat_id])})", fx), reply_markup=player_buttons(spd))
    else:
        queues[chat_id] = [(url, title, dur_str, req_by, is_video)]
        try:
            await call_py.play(chat_id, build_stream(url, is_video, speed=spd, fx=fx))
            await msg.edit_text(format_now_playing(title, dur_str, req_by, is_video, spd, "sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ", fx), reply_markup=player_buttons(spd))
        except Exception as e:
            queues.pop(chat_id, None)
            await msg.edit_text(f"❌ Pehle Group ka <b>Voice Chat</b> start karein!\n<code>{e}</code>")

@call_py.on_update(fl.stream_end())
async def stream_end_handler(_, update):
    chat_id = update.chat_id
    if chat_id in queues and len(queues[chat_id]) > 0:
        if chat_id not in loop_chats: queues[chat_id].pop(0)
        if len(queues[chat_id]) > 0:
            url, title, dur_str, req_by, is_video = queues[chat_id][0]
            spd, fx = chat_speeds.get(chat_id, 1.0), chat_fx.get(chat_id, "normal")
            await call_py.play(chat_id, build_stream(url, is_video, speed=spd, fx=fx))
            await app.send_message(chat_id, format_now_playing(title, dur_str, req_by, is_video, spd, "sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ", fx), reply_markup=player_buttons(spd))
            return
    queues.pop(chat_id, None)
    await call_py.leave_call(chat_id)

@app.on_message(filters.command(["pause", "resume", "skip", "stop", "loop", "queue", "join", "leave"], prefixes=["/", "!"]) & filters.group)
async def vc_controls(_, message: Message):
    chat_id = message.chat.id
    cmd = message.command[0].lower()
    try:
        if cmd == "join":
            if not await is_admin(chat_id, message.from_user.id): return
            ok, info = await ensure_assistant_joined(chat_id)
            await message.reply_text("✅ <b>ᴀssɪsᴛᴀɴᴛ ᴊᴏɪɴᴇᴅ!</b>" if ok else f"❌ <code>{info}</code>")
        elif cmd == "leave":
            if not await is_admin(chat_id, message.from_user.id): return
            queues.pop(chat_id, None)
            try: await call_py.leave_call(chat_id)
            except: pass
            await assistant.leave_chat(chat_id)
            await message.reply_text("👋 <b>ᴀssɪsᴛᴀɴᴛ ʟᴇғᴛ ᴛʜᴇ ɢʀᴏᴜᴘ.</b>")
        elif cmd == "loop":
            if chat_id in loop_chats:
                loop_chats.remove(chat_id)
                await message.reply_text("🔁 <b>ʟᴏᴏᴘ ᴅɪsᴀʙʟᴇᴅ.</b>")
            else:
                loop_chats.add(chat_id)
                await message.reply_text("🔂 <b>ʟᴏᴏᴘ ᴇɴᴀʙʟᴇᴅ!</b>")
        elif cmd == "queue":
            if chat_id not in queues or not queues[chat_id]: return await message.reply_text("📭 <b>ǫᴜᴇᴜᴇ ɪs ᴇᴍᴘᴛʏ.</b>")
            txt = "<b>📜 ᴄᴜʀʀᴇɴᴛ ǫᴜᴇᴜᴇ:</b>\n\n" + "\n".join([f"<b>{i}.</b> {x[1]}" for i, x in enumerate(queues[chat_id], 1)])
            await message.reply_text(txt)
        elif cmd == "pause":
            await call_py.pause(chat_id)
            await message.reply_text("⏸️ <b>ᴘᴀᴜsᴇᴅ.</b>")
        elif cmd == "resume":
            await call_py.resume(chat_id)
            await message.reply_text("▶️ <b>ʀᴇsᴜᴍᴇᴅ.</b>")
        elif cmd == "skip":
            if chat_id in queues and len(queues[chat_id]) > 1:
                queues[chat_id].pop(0)
                url, title, dur_str, req_by, is_video = queues[chat_id][0]
                spd, fx = chat_speeds.get(chat_id, 1.0), chat_fx.get(chat_id, "normal")
                await call_py.play(chat_id, build_stream(url, is_video, speed=spd, fx=fx))
                await message.reply_text(format_now_playing(title, dur_str, req_by, is_video, spd, "sᴋɪᴘᴘᴇᴅ • ɴᴏᴡ ᴘʟᴀʏɪɴɢ", fx), reply_markup=player_buttons(spd))
            else:
                queues.pop(chat_id, None)
                await call_py.leave_call(chat_id)
                await message.reply_text("⏹️ <b>ǫᴜᴇᴜᴇ ᴇɴᴅᴇᴅ.</b>")
        elif cmd == "stop":
            queues.pop(chat_id, None)
            await call_py.leave_call(chat_id)
            await message.reply_text("⏹️ <b>sᴛᴏᴘᴘᴇᴅ.</b>")
    except Exception as e:
        await message.reply_text(f"❌ <code>{e}</code>")

@app.on_callback_query(filters.regex("^(vc_|spd_|fx_)"))
async def vc_callback(_, query: CallbackQuery):
    chat_id = query.message.chat.id
    action = query.data
    try:
        if action == "vc_close": return await query.message.delete()
        elif action == "vc_pause":
            await call_py.pause(chat_id)
            await query.answer("⏸️ Paused!")
        elif action == "vc_resume":
            await call_py.resume(chat_id)
            await query.answer("▶️ Resumed!")
        elif action.startswith("spd_") or action.startswith("fx_"):
            if not await check_vip_member(query.from_user):
                return await query.answer("🔒 VIP Only! Join @u_p_d_a_ted & <a href='https://t.me/+2gBx8WQed8o3MTlk'>ᴊᴏɪɴ sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ</a> first.", show_alert=True)
            if chat_id not in queues or not queues[chat_id]:
                return await query.answer("❌ Koi song nahi chal raha.", show_alert=True)
            if action.startswith("spd_"):
                chat_speeds[chat_id] = float(action.split("_")[1])
            else:
                chat_fx[chat_id] = action.split("_")[1]
            spd, fx = chat_speeds.get(chat_id, 1.0), chat_fx.get(chat_id, "normal")
            url, title, dur_str, req_by, is_video = queues[chat_id][0]
            await query.answer(f"🎚️ Applied {spd}x | {fx.upper()}!")
            await call_py.play(chat_id, build_stream(url, is_video, speed=spd, fx=fx))
            await query.message.edit_text(format_now_playing(title, dur_str, req_by, is_video, spd, "sᴛʀᴇᴀᴍ ᴜᴘᴅᴀᴛᴇᴅ", fx), reply_markup=player_buttons(spd))
        elif action == "vc_lyrics":
            if not await check_vip_member(query.from_user):
                return await query.answer("🔒 VIP Only!", show_alert=True)
            if chat_id not in queues or not queues[chat_id]: return
            clean_title = re.sub(r"[\(\[\|].*", "", queues[chat_id][0][1]).strip()
            await query.answer("📜 Fetching Lyrics...")
            req = urllib.request.urlopen(f"https://lrclib.net/api/search?q={urllib.parse.quote(clean_title)}", timeout=8)
            data = json.loads(req.read().decode())
            if not data: return await app.send_message(chat_id, f"❌ Lyrics nahi mile.")
            await app.send_message(chat_id, f"📜 <b>ʟʏʀɪᴄs : {clean_title}</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n<code>{(data[0].get('plainLyrics') or '')[:3600]}</code>")
        elif action == "vc_mp3":
            if not await check_vip_member(query.from_user):
                return await query.answer("🔒 VIP Only!", show_alert=True)
            if chat_id not in queues or not queues[chat_id]: return
            title = queues[chat_id][0][1]
            await query.answer("📥 Downloading MP3...")
            st = await app.send_message(chat_id, f"📥 <b>ᴅᴏᴡɴʟᴏᴀᴅɪɴɢ ᴍᴘ3 :</b> {title}...")
            loop = asyncio.get_event_loop()
            mp3_path, t_name, dur, uploader = await loop.run_in_executor(None, download_media_file, title, False)
            await app.send_audio(chat_id=chat_id, audio=mp3_path, title=t_name, performer=uploader, duration=dur, caption=f"💎 <b>ᴠɪᴘ ᴍᴘ3</b>\n❄ {t_name}")
            await st.delete()
            if os.path.exists(mp3_path): os.remove(mp3_path)
        elif action == "vc_loop":
            if chat_id in loop_chats: loop_chats.remove(chat_id); await query.answer("🔁 Loop OFF")
            else: loop_chats.add(chat_id); await query.answer("🔂 Loop ON")
        elif action == "vc_skip":
            if chat_id in queues and len(queues[chat_id]) > 1:
                queues[chat_id].pop(0)
                url, title, dur_str, req_by, is_video = queues[chat_id][0]
                spd, fx = chat_speeds.get(chat_id, 1.0), chat_fx.get(chat_id, "normal")
                await call_py.play(chat_id, build_stream(url, is_video, speed=spd, fx=fx))
                await query.message.edit_text(format_now_playing(title, dur_str, req_by, is_video, spd, "sᴋɪᴘᴘᴇᴅ • ɴᴏᴡ ᴘʟᴀʏɪɴɢ", fx), reply_markup=player_buttons(spd))
            else:
                queues.pop(chat_id, None)
                await call_py.leave_call(chat_id)
                await query.message.edit_text("⏹️ <b>ǫᴜᴇᴜᴇ ᴇɴᴅᴇᴅ.</b>")
        elif action == "vc_stop":
            queues.pop(chat_id, None)
            await call_py.leave_call(chat_id)
            await query.message.edit_text(f"⏹️ <b>sᴛᴏᴘᴘᴇᴅ ʙʏ {query.from_user.mention}</b>")
    except Exception as e:
        await query.answer(f"Error: {e}", show_alert=True)

# ================= ROSE MANAGEMENT & GUARDS =================
@app.on_message(filters.command("fsub", prefixes=["/", "!"]) & filters.group)
async def fsub_cmd(_, message: Message):
    if not await is_admin(message.chat.id, message.from_user.id) or len(message.command) < 2: return
    cid = str(message.chat.id)
    if message.command[1].lower() == "off":
        DB["fsub"].pop(cid, None); save_db(); await message.reply_text("🚫 <b>ғᴏʀᴄᴇ sᴜʙsᴄʀɪʙᴇ ᴅɪsᴀʙʟᴇᴅ.</b>")
    else:
        DB["fsub"][cid] = message.command[1]; save_db(); await message.reply_text(f"✅ <b>ғᴏʀᴄᴇ sᴜʙsᴄʀɪʙᴇ :</b> {message.command[1]}")

@app.on_message(filters.command("afk", prefixes=["/", "!"]))
async def afk_cmd(_, message: Message):
    if not message.from_user: return
    reason = " ".join(message.command[1:]) or "Busy right now"
    afk_users[message.from_user.id] = (time.time(), reason)
    await message.reply_text(f"💤 {message.from_user.mention} <b>ɪs ɴᴏᴡ ᴀғᴋ!</b>\n📝 <b>ʀᴇᴀsᴏɴ :</b> {reason}")

@app.on_message(filters.command(["ban", "unban", "mute", "unmute", "kick"], prefixes=["/", "!"]) & filters.group)
async def admin_actions(_, message: Message):
    if not await is_admin(message.chat.id, message.from_user.id): return
    cmd = message.command[0].lower()
    if cmd == "unban" and len(message.command) > 1:
        await app.unban_chat_member(message.chat.id, int(message.command[1]))
        return await message.reply_text("✅ ᴜɴʙᴀɴɴᴇᴅ.")
    if not message.reply_to_message: return
    target = message.reply_to_message.from_user
    if await is_admin(message.chat.id, target.id): return
    if cmd == "ban": await app.ban_chat_member(message.chat.id, target.id); await message.reply_text(f"🔨 <b>{target.first_name}</b> ʙᴀɴɴᴇᴅ.")
    elif cmd == "kick": await app.ban_chat_member(message.chat.id, target.id); await app.unban_chat_member(message.chat.id, target.id); await message.reply_text(f"👢 <b>{target.first_name}</b> ᴋɪᴄᴋᴇᴅ.")
    elif cmd == "mute": await app.restrict_chat_member(message.chat.id, target.id, ChatPermissions()); await message.reply_text(f"🔇 <b>{target.first_name}</b> ᴍᴜᴛᴇᴅ.")
    elif cmd == "unmute": await app.restrict_chat_member(message.chat.id, target.id, ChatPermissions(can_send_messages=True)); await message.reply_text(f"🔊 <b>{target.first_name}</b> ᴜɴᴍᴜᴛᴇᴅ.")

@app.on_message(filters.command(["warn", "unwarn", "warns"], prefixes=["/", "!"]) & filters.group)
async def warn_system(_, message: Message):
    if not await is_admin(message.chat.id, message.from_user.id) or not message.reply_to_message: return
    target = message.reply_to_message.from_user
    if await is_admin(message.chat.id, target.id): return
    key = f"{message.chat.id}_{target.id}"
    cmd = message.command[0].lower()
    if cmd == "warn":
        DB["warns"][key] = DB["warns"].get(key, 0) + 1; save_db()
        if DB["warns"][key] >= 3:
            await app.ban_chat_member(message.chat.id, target.id); DB["warns"][key] = 0; save_db()
            await message.reply_text(f"🚫 <b>{target.first_name}</b> 3/3 ᴡᴀʀɴs & ʙᴀɴɴᴇᴅ!")
        else:
            await message.reply_text(f"⚠️ <b>ᴡᴀʀɴ ({DB['warns'][key]}/3)</b> ғᴏʀ {target.mention}")
    elif cmd == "unwarn":
        DB["warns"][key] = max(0, DB["warns"].get(key, 0) - 1); save_db()
        await message.reply_text(f"✅ ᴡᴀʀɴ ʀᴇᴍᴏᴠᴇᴅ ({DB['warns'][key]}/3)")
    elif cmd == "warns":
        await message.reply_text(f"⚠️ {target.first_name} : <b>{DB['warns'].get(key, 0)}/3</b>")

@app.on_message(filters.command(["purge", "del", "pin", "unpin", "lock", "unlock"], prefixes=["/", "!"]) & filters.group)
async def util_cmds(_, message: Message):
    if not await is_admin(message.chat.id, message.from_user.id): return
    cmd = message.command[0].lower()
    if cmd == "del" and message.reply_to_message:
        await message.reply_to_message.delete(); await message.delete()
    elif cmd == "purge" and message.reply_to_message:
        ids = list(range(message.reply_to_message.id, message.id + 1))
        for i in range(0, len(ids), 100):
            try: await app.delete_messages(message.chat.id, ids[i:i+100])
            except: pass
    elif cmd == "pin" and message.reply_to_message: await message.reply_to_message.pin(); await message.reply_text("📌 ᴘɪɴɴᴇᴅ!")
    elif cmd == "unpin": await app.unpin_chat_message(message.chat.id); await message.reply_text("📍 ᴜɴᴘɪɴɴᴇᴅ!")
    elif cmd == "lock": await app.set_chat_permissions(message.chat.id, ChatPermissions()); await message.reply_text("🔒 ɢʀᴏᴜᴘ ʟᴏᴄᴋᴇᴅ!")
    elif cmd == "unlock": await app.set_chat_permissions(message.chat.id, ChatPermissions(can_send_messages=True, can_send_media_messages=True, can_send_other_messages=True)); await message.reply_text("🔓 ɢʀᴏᴜᴘ ᴜɴʟᴏᴄᴋᴇᴅ!")

@app.on_message(filters.command(["save", "get", "notes", "clear", "filter", "filters", "stopfilter", "setrules", "rules"], prefixes=["/", "!"]) & filters.group)
async def data_cmds(_, message: Message):
    cid, cmd = str(message.chat.id), message.command[0].lower()
    DB["notes"].setdefault(cid, {}); DB["filters"].setdefault(cid, {})
    if cmd == "save" and await is_admin(message.chat.id, message.from_user.id) and len(message.command) > 1 and message.reply_to_message:
        DB["notes"][cid][message.command[1].lower()] = message.reply_to_message.text or "Note"; save_db()
        await message.reply_text(f"📝 ɴᴏᴛᴇ <code>#{message.command[1].lower()}</code> sᴀᴠᴇᴅ!")
    elif cmd == "notes":
        await message.reply_text("<b>📝 ɴᴏᴛᴇs:</b>\n" + ("\n".join([f"• <code>#{k}</code>" for k in DB["notes"][cid]]) or "None"))
    elif cmd == "clear" and await is_admin(message.chat.id, message.from_user.id) and len(message.command) > 1:
        DB["notes"][cid].pop(message.command[1].lower(), None); save_db(); await message.reply_text("🗑️ ᴅᴇʟᴇᴛᴇᴅ.")
    elif cmd == "filter" and await is_admin(message.chat.id, message.from_user.id) and len(message.command) > 1 and message.reply_to_message:
        DB["filters"][cid][message.command[1].lower()] = message.reply_to_message.text or "Reply"; save_db()
        await message.reply_text(f"🤖 ғɪʟᴛᴇʀ <code>{message.command[1].lower()}</code> sᴇᴛ!")
    elif cmd == "filters":
        await message.reply_text("<b>🤖 ғɪʟᴛᴇʀs:</b>\n" + ("\n".join([f"• <code>{k}</code>" for k in DB["filters"][cid]]) or "None"))
    elif cmd == "stopfilter" and await is_admin(message.chat.id, message.from_user.id) and len(message.command) > 1:
        DB["filters"][cid].pop(message.command[1].lower(), None); save_db(); await message.reply_text("🗑️ ʀᴇᴍᴏᴠᴇᴅ.")
    elif cmd == "setrules" and await is_admin(message.chat.id, message.from_user.id) and len(message.command) > 1:
        DB["rules"][cid] = message.text.split(None, 1)[1]; save_db(); await message.reply_text("📜 ʀᴜʟᴇs sᴀᴠᴇᴅ!")
    elif cmd == "rules":
        await message.reply_text(f"<b>📜 ɢʀᴏᴜᴘ ʀᴜʟᴇs:</b>\n\n{DB['rules'].get(cid, 'No rules set.')}")

@app.on_message(filters.command(["id", "info"], prefixes=["/", "!"]))
async def info_cmds(_, message: Message):
    user = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    if message.command[0].lower() == "id":
        await message.reply_text(f"👤 <b>ᴜsᴇʀ ɪᴅ :</b> <code>{user.id}</code>\n💬 <b>ᴄʜᴀᴛ ɪᴅ :</b> <code>{message.chat.id}</code>")
    else:
        vip_st = "👑 Owner" if is_owner(user) else ("💎 VIP Member" if await check_vip_member(user) else "🆓 Free User")
        await message.reply_text(f"<b>ℹ️ ᴜsᴇʀ ɪɴғᴏ:</b>\n\n➻ <b>ɴᴀᴍᴇ :</b> {user.first_name}\n➻ <b>ɪᴅ :</b> <code>{user.id}</code>\n➻ <b>sᴛᴀᴛᴜs :</b> {vip_st}")

@app.on_message(filters.command(["autodelete", "biolink", "antiedit", "antilink", "antiabuse", "antiflood", "welcome", "cleanservice", "setdelay"], prefixes=["/", "!"]) & filters.group)
async def toggle_settings(_, message: Message):
    if not await is_admin(message.chat.id, message.from_user.id) or len(message.command) < 2: return
    cmd, arg = message.command[0].lower(), message.command[1].lower()
    cfg = get_cfg(message.chat.id)
    if cmd == "setdelay":
        sec = parse_time(arg)
        if sec: cfg["delay"] = sec; save_db(); await message.reply_text(f"⏳ ᴅᴇʟᴀʏ : <code>{arg}</code>")
    else:
        cfg[cmd] = arg in ["on", "enable"]; save_db()
        await message.reply_text(f"{'✅' if cfg[cmd] else '🚫'} <b>{cmd.upper()}</b> {'ᴇɴᴀʙʟᴇᴅ' if cfg[cmd] else 'ᴅɪsᴀʙʟᴇᴅ'}!")

# ================= SERVICE, EDIT GUARD & MAIN SCANNER =================
@app.on_message(filters.service & filters.group)
async def service_handler(_, message: Message):
    track_entity(message.chat.id)
    cfg = get_cfg(message.chat.id)
    if message.new_chat_members and cfg["welcome"]:
        for member in message.new_chat_members:
            if member.id in DB["gbans"]:
                try: await app.ban_chat_member(message.chat.id, member.id)
                except: pass
                continue
            if not member.is_bot:
                w = await app.send_message(message.chat.id, f"👋 ʜᴇʏ {member.mention}, ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ <b>{message.chat.title}</b>! ✨")
                asyncio.create_task(auto_del_task(message.chat.id, w.id, 25))
    if cfg["cleanservice"] and not (message.video_chat_started or message.video_chat_ended or message.video_chat_members_invited):
        try: await message.delete()
        except: pass

@app.on_edited_message(filters.group)
async def edit_guard(_, message: Message):
    cfg = get_cfg(message.chat.id)
    if not cfg["antiedit"] or not message.from_user or await is_admin(message.chat.id, message.from_user.id): return
    try:
        await message.delete()
        w = await message.reply_text(f"⚠️ {message.from_user.mention}, ᴇᴅɪᴛɪɴɢ ᴍᴇssᴀɢᴇs ɪs ɴᴏᴛ ᴀʟʟᴏᴡᴇᴅ!")
        asyncio.create_task(auto_del_task(message.chat.id, w.id, 5))
    except: pass

@app.on_message(filters.group & ~filters.service, group=1)
async def group_protector(_, message: Message):
    if not message.from_user: return
    chat_id, user_id = message.chat.id, message.from_user.id
    is_owner(message.from_user)
    if user_id in DB["gbans"]:
        try: await app.ban_chat_member(chat_id, user_id)
        except: pass
        return

    cid = str(chat_id)
    track_entity(chat_id, user_id)
    cfg = get_cfg(chat_id)
    admin = await is_admin(chat_id, user_id)
    raw_text = message.text or message.caption or ""
    text = raw_text.lower().strip()

    if chat_id in active_games and text == active_games[chat_id]["answer"]:
        active_games.pop(chat_id)
        uid_str = str(user_id)
        DB["scores"].setdefault(uid_str, {"name": message.from_user.first_name, "pts": 0})
        DB["scores"][uid_str]["pts"] += 10
        DB["scores"][uid_str]["name"] = message.from_user.first_name
        save_db()
        await message.reply_text(f"🎉 <b>{message.from_user.mention} ᴡᴏɴ!</b> +10 pts (ᴛᴏᴛᴀʟ: <code>{DB['scores'][uid_str]['pts']} pts</code>)")

    if chat_id in ghost_chats:
        asyncio.create_task(auto_del_task(chat_id, message.id, 15))

    if user_id in afk_users and not text.startswith(("/afk", "!afk")):
        since, _ = afk_users.pop(user_id)
        await message.reply_text(f"👋 ᴡᴇʟᴄᴏᴍᴇ ʙᴀᴄᴋ {message.from_user.mention}! (ᴀғᴋ: <code>{int((time.time()-since)//60)}m</code>)")

    if message.reply_to_message and message.reply_to_message.from_user and message.reply_to_message.from_user.id in afk_users:
        since, reason = afk_users[message.reply_to_message.from_user.id]
        await message.reply_text(f"💤 {message.reply_to_message.from_user.mention} ɪs ᴀғᴋ ({int((time.time()-since)//60)}m ᴀɢᴏ)\n📝 <b>ʀᴇᴀsᴏɴ :</b> {reason}")

    if text.startswith("#") and len(text) > 1:
        n = text[1:].split()[0]
        if n in DB["notes"].get(cid, {}): await message.reply_text(DB["notes"][cid][n])

    for kw, rtxt in DB["filters"].get(cid, {}).items():
        if re.search(rf"\b{re.escape(kw)}\b", text):
            await message.reply_text(rtxt); break

    if not admin:
        if cid in DB["fsub"]:
            ch = DB["fsub"][cid]
            try:
                mem = await app.get_chat_member(ch, user_id)
                if mem.status in [enums.ChatMemberStatus.BANNED, enums.ChatMemberStatus.LEFT]: raise Exception()
            except:
                try:
                    await message.delete()
                    btn = InlineKeyboardMarkup([[InlineKeyboardButton("📢 ᴊᴏɪɴ ᴄʜᴀɴɴᴇʟ", url=f"https://t.me/{ch.replace('@','')}")]])
                    w = await app.send_message(chat_id, f"🚫 {message.from_user.mention}, ᴊᴏɪɴ {ch} ᴛᴏ ᴄʜᴀᴛ!", reply_markup=btn)
                    asyncio.create_task(auto_del_task(chat_id, w.id, 10)); return
                except: pass

        if cfg["antiflood"]:
            now = time.time()
            times = [t for t in flood_tracker.get((chat_id, user_id), []) if now - t < 4]
            times.append(now); flood_tracker[(chat_id, user_id)] = times
            if len(times) >= 5:
                try:
                    await app.restrict_chat_member(chat_id, user_id, ChatPermissions())
                    flood_tracker[(chat_id, user_id)] = []
                    w = await app.send_message(chat_id, f"🌊 {message.from_user.mention} ᴍᴜᴛᴇᴅ ғᴏʀ ғʟᴏᴏᴅɪɴɢ!")
                    asyncio.create_task(auto_del_task(chat_id, w.id, 8)); return
                except: pass

        if cfg["biolink"]:
            try:
                now_b = time.time()
                if user_id not in BIO_CACHE or now_b - BIO_CACHE[user_id][1] > 600:
                    fu = await app.get_chat(user_id)
                    BIO_CACHE[user_id] = ((fu.bio or "").lower(), now_b)
                if any(x in BIO_CACHE[user_id][0] for x in ["http://", "https://", "t.me/", "@", ".com", ".in"]):
                    await message.delete()
                    w = await app.send_message(chat_id, f"🚫 {message.from_user.mention}, ʀᴇᴍᴏᴠᴇ ʟɪɴᴋ ғʀᴏᴍ ʙɪᴏ!")
                    asyncio.create_task(auto_del_task(chat_id, w.id, 6)); return
            except: pass

        if cfg["antilink"] and any(x in text for x in ["http://", "https://", "t.me/", "@"]):
            try:
                await message.delete()
                w = await app.send_message(chat_id, f"🔗 {message.from_user.mention}, ʟɪɴᴋs ɴᴏᴛ ᴀʟʟᴏᴡᴇᴅ!")
                asyncio.create_task(auto_del_task(chat_id, w.id, 5)); return
            except: pass

        if cfg["antiabuse"] and any(w in re.findall(r'\w+', text) for w in ABUSE_WORDS):
            try:
                await message.delete()
                w = await app.send_message(chat_id, f"🤬 {message.from_user.mention}, ᴀʙᴜsᴇ ɴᴏᴛ ᴀʟʟᴏᴡᴇᴅ!")
                asyncio.create_task(auto_del_task(chat_id, w.id, 5)); return
            except: pass

    if cfg["autodelete"]:
        asyncio.create_task(auto_del_task(chat_id, message.id, cfg["delay"]))


def send_api_colored_msg(chat_id, text, keyboard_rows, edit_msg_id=None):
    import json, urllib.request, ssl
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    method = "editMessageText" if edit_msg_id else "sendMessage"
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    body = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
        "reply_markup": {"inline_keyboard": keyboard_rows}
    }
    if edit_msg_id:
        body["message_id"] = edit_msg_id
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10, context=ctx) as resp:
        return json.loads(resp.read().decode("utf-8"))

def get_royal_start_data(user_mention, bot_username):
    text = (
        f"ʜᴇʏ {user_mention} ❄\n\n"
        f"๏ ᴛʜɪs ɪs <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ✘ ᴜʟᴛʀᴀ sᴜɪᴛᴇ 👑 」</b> !\n\n"
        f"➻ ᴀ ғᴀsᴛ & ᴘᴏᴡᴇʀғᴜʟ ᴛᴇʟᴇɢʀᴀᴍ ᴠᴄ ᴍᴜsɪᴄ ᴘʟᴀʏᴇʀ, ɢᴀᴍᴇs & ɢʀᴏᴜᴘ ᴘʀᴏᴛᴇᴄᴛᴏʀ ʙᴏᴛ.\n\n"
        f"<code>┌──────────────────────────┐</code>\n"
        f"<code>├★ ᴏᴡɴᴇʀ   :</code> @THAKUR_YUVII\n"
        f"<code>├★ ᴜᴘᴅᴀᴛᴇs :</code> @u_p_d_a_ted\n"
        f"<code>├★ sᴜᴘᴘᴏʀᴛ :</code> <a href='https://t.me/+2gBx8WQed8o3MTlk'>ᴊᴏɪɴ sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ</a>\n"
        f"<code>└──────────────────────────┘</code>\n\n"
        f"๏ ᴄʟɪᴄᴋ ᴏɴ ᴛʜᴇ ʜᴇʟᴘ ʙᴜᴛᴛᴏɴ ᴛᴏ ɢᴇᴛ ɪɴғᴏʀᴍᴀᴛɪᴏɴ ᴀʙᴏᴜᴛ ᴍʏ ᴍᴏᴅᴜʟᴇs ᴀɴᴅ ᴄᴏᴍᴍᴀɴᴅs."
    )
    rows = [
        [{"text": "➕ ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ ➕", "url": f"https://t.me/{bot_username}?startgroup=true", "style": "success"}],
        [
            {"text": "📖 ʜᴇʟᴘ & ᴍᴜsɪᴄ", "callback_data": "help_main", "style": "primary"},
            {"text": "🔥 ᴜʟᴛʀᴀ ᴠɪᴘ (ʜᴇʟᴘ 2)", "callback_data": "help_2", "style": "danger"}
        ],
        [
            {"text": "🎓 ʜᴇʟᴘ 3 • sᴛᴜᴅʏ & ᴀɪ", "callback_data": "open_help3_inline", "style": "success"},
            {"text": "🛠️ ʜᴇʟᴘ 4 • ᴘʀᴏ ᴛᴏᴏʟs", "callback_data": "open_help4_inline", "style": "primary"}
        ],
        [
            {"text": "👑 ᴏᴡɴᴇʀ", "url": "https://t.me/THAKUR_YUVII", "style": "primary"},
            {"text": "💬 sᴜᴘᴘᴏʀᴛ", "url": "https://t.me/+2gBx8WQed8o3MTlk", "style": "success"},
            {"text": "📢 ᴜᴘᴅᴀᴛᴇs", "url": "https://t.me/u_p_d_a_ted", "style": "primary"}
        ]
    ]
    return text, rows

@app.on_message(filters.command("old_disabled_start", prefixes=["/", "!"]) & ~filters.forwarded, group=-5)
async def royal_clean_start(client, message):
    me = await client.get_me()
    mention = message.from_user.mention if message.from_user else "User"
    txt, rows = get_royal_start_data(mention, me.username)
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, send_api_colored_msg, message.chat.id, txt, rows, None)
    message.stop_propagation()

@app.on_callback_query(filters.regex("^(open_help3_inline|back_to_royal_start)$"), group=-5)
async def help3_inline_switch(client, cq):
    loop = asyncio.get_event_loop()
    if cq.data == "open_help3_inline":
        from plugins.help3_premium import get_help3_text, get_help3_colored_rows
        rows = get_help3_colored_rows()
        rows.append([{"text": "⬅️ ʙᴀᴄᴋ ᴛᴏ ʜᴏᴍᴇ", "callback_data": "back_to_royal_start", "style": "primary"}])
        await loop.run_in_executor(None, send_api_colored_msg, cq.message.chat.id, get_help3_text(), rows, cq.message.id)
    else:
        me = await client.get_me()
        mention = cq.from_user.mention if cq.from_user else "User"
        txt, rows = get_royal_start_data(mention, me.username)
        await loop.run_in_executor(None, send_api_colored_msg, cq.message.chat.id, txt, rows, cq.message.id)
    await cq.answer()

async def main():
    await app.start()
    await call_py.start()
    print("✅ Yuvii Ultra 15-VIP + Baka Couples + Games + Rose Guard Online!")
    await asyncio.Event().wait()

if __name__ == "__main__":
    app.run(main())
