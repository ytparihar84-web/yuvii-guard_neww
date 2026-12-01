import re
import ssl
import json
import random
import asyncio
import urllib.request
from pyrogram import Client, filters, enums
from pyrogram.types import Message

# Agar screenshot wali nayi key use karni ho toh copy icon dabakar yahan paste kar dein:
API_KEY = "AQ.Ab8RN6JeowBKuSlWz77fcJpKINPZug_b8dlI3B8JmWHi3csVDQ"
OWNER_IDS = {8790453568}
OWNER_USERNAME = "@THAKUR_YUVII"

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

CHATBOT_DISABLED = set()
USER_MEMORY = {}

YUVII_CALL_REPLIES = [
    "👑 <b>ʏᴜᴠɪɪ</b> sᴇ ᴋʏᴀ ᴋᴀᴀᴍ ʜᴀɪ ʙᴀᴛᴀɪʏᴇ? ᴍᴀɪɴ ᴀᴀᴘᴋᴀ ᴍᴇssᴀɢᴇ ᴜɴᴋᴏ ᴘᴇʀsᴏɴᴀʟ ᴅᴍ ᴍᴇ sᴇɴᴅ ᴋᴀʀ ᴅᴇᴛᴀ ʜᴏᴏɴ! 📩✨",
    "⚡ <b>ʏᴜᴠɪɪ ʙʜᴀɪ</b> ᴀʙʜɪ ᴛʜᴏᴅᴀ ʙᴜsʏ ʜᴀɪɴ — ʙᴀᴛᴀᴏ ᴋʏᴀ ᴋᴀᴀᴍ ʜᴀɪ? ᴍᴀɪɴ ᴀʙʜɪ ᴜɴʜᴇɪɴ ɪɴғᴏʀᴍ ᴋᴀʀ ᴅᴇᴛᴀ ʜᴏᴏɴ! 🚀",
    "🔥 ᴏʏᴇ! <b>ʏᴜᴠɪɪ</b> ᴋᴏ ʏᴀᴀᴅ ᴋɪʏᴀ? ᴊᴏ ʙʜɪ ʙᴏʟɴᴀ ʜᴀɪ ʏᴀʜᴀɴ ʟɪᴋʜ ᴅᴏ, ᴍᴀɪɴ ᴜɴᴋᴇ ᴅᴍ ᴍᴇ ᴘᴀʜᴜɴᴄʜᴀ ᴅᴜɴɢᴀ! 💌",
    "😎 ᴍᴀɪɴ <b>ʏᴜᴠɪɪ</b> ᴋᴀ ᴘᴇʀsᴏɴᴀʟ ᴀssɪsᴛᴀɴᴛ ʜᴏᴏɴ! ʙᴀᴛᴀɪʏᴇ ᴋʏᴀ ᴋᴀᴀᴍ ʜᴀɪ ᴜɴsᴇ? ᴛᴜʀᴀɴᴛ ᴍᴇssᴀɢᴇ ʙʜᴇᴊ ᴅᴇᴛᴀ ʜᴏᴏɴ! 📲"
]

YUVII_INTRO_REPLIES = [
    f"👑 <b>ʏᴜᴠɪɪ ({OWNER_USERNAME})</b> ɪs ɢʀᴏᴜᴘ ᴀᴜʀ ᴍᴇʀᴇ ᴀsʟɪ ʙᴏss ʜᴀɪɴ! ᴇᴋᴅᴜᴍ ʀᴏʏᴀʟ ᴀᴛᴛɪᴛᴜᴅᴇ, ᴛᴇᴢ ᴅɪᴍᴀᴀɢ ᴀᴜʀ ᴅɪʟ ᴋᴇ ʙᴀᴅsʜᴀʜ! 🔥🦁",
    f"⚡ <b>ʏᴜᴠɪɪ ({OWNER_USERNAME})</b> ᴋᴏ ɴᴀʜɪ ᴊᴀᴀɴᴛᴇ? ʏᴇ ᴡᴏʜɪ ʜᴀɪɴ ᴊɪɴᴋᴇ ɪsʜᴀᴀʀᴇ ᴘᴀʀ ᴍᴀɪɴ ᴄʜᴀʟᴛᴀ ʜᴏᴏɴ — ᴛᴇᴄʜ ᴋɪɴɢ ᴀᴜʀ ɢʀᴏᴜᴘ ᴋɪ ᴊᴀᴀɴ! 🚀👑",
    f"💎 <b>ʏᴜᴠɪɪ ({OWNER_USERNAME})</b> ɴᴀᴀᴍ ʜɪ ᴋᴀᴀғɪ ʜᴀɪ! ᴍᴇʀᴇ ᴏᴡɴᴇʀ, ᴇᴋ ɴᴜᴍʙᴇʀ ᴋᴇ ʏᴀᴀʀᴏɴ ᴋᴇ ʏᴀᴀʀ ᴀᴜʀ ғᴜʟʟ ᴠɪᴘ ᴘᴇʀsᴏɴᴀʟɪᴛʏ! 😎✨",
    f"🔥 <b>ʏᴜᴠɪɪ ({OWNER_USERNAME})</b> ɪs ʙᴏᴛ ᴋᴇ ᴄʀᴇᴀᴛᴏʀ ᴀᴜʀ ᴍᴀsᴛᴇʀ ʜᴀɪɴ! ᴜɴsᴇ ʙᴀᴀᴛ ᴋᴀʀɴɪ ʜᴏ ᴛᴏʜ ᴛᴀɢ ᴋᴀʀᴏ ʏᴀ ᴅɪʀᴇᴄᴛ ᴅᴍ ᴋᴀʀᴏ! 👑💫"
]

def check_is_boss(user):
    if not user:
        return False
    if user.id in OWNER_IDS:
        return True
    if user.username and user.username.lower() == "thakur_yuvii":
        OWNER_IDS.add(user.id)
        return True
    if "ʏᴜᴠɪɪ" in (user.first_name or "") or "yuvii" in (user.first_name or "").lower():
        return True
    return False

def ask_real_ai(user_id, user_name, prompt, is_boss=False):
    if is_boss:
        sys_prompt = (
            f"Tu Telegram group ka sabse smart 'Yuvii Chat Bot' hai aur abhi tere asli Owner/Boss Yuvii Thakur ({OWNER_USERNAME}) tujhse baat kar rahe hain! "
            "Rules: Unhe hamesha full respect + dosti ke saath 'Boss', 'Yuvii Bhai', ya 'Malik' bolkar Hinglish me 1-2 lines me jawab de. "
            "Kabhi bhi unhe roast mat kar ya tu-tadak mat kar."
        )
    else:
        sys_prompt = (
            f"Tu Telegram group ka sabse popular 'Yuvii Chat Bot' hai — ekdum witty, funny aur savage Hinglish dost. "
            f"Tera boss Yuvii Thakur ({OWNER_USERNAME}) hai. User '{user_name}' se natural Hinglish me 1-2 chhoti lines me masti-bhara jawab de. "
            "Kabhi bhi 'Main ek AI hoon' mat bol."
        )

    history = USER_MEMORY.get(user_id, [])
    history_str = "\n".join(history[-4:])
    full_text = f"Current Year: 2026. Always use live Google Search for current leaders, news, scores, and real-time facts.\n{sys_prompt}\n\nRecent chat:\n{history_str}\n{user_name}: {prompt}\nYuvii Chat Bot:"

    payload = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": full_text}]}],
        "tools": [{"google_search": {}}],
        "generationConfig": {"temperature": 0.9, "maxOutputTokens": 220}
    }).encode("utf-8")

    # CRITICAL FIX: Send AQ. key in 'x-goog-api-key' HTTP header (NOT ?key= in URL)
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": API_KEY.strip()
    }

    models = [
        "gemini-2.5-flash",
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite",
        "gemini-2.0-flash"
    ]

    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            req = urllib.request.Request(url, data=payload, headers=headers)
            with urllib.request.urlopen(req, timeout=8, context=CTX) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                ans = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                if ans:
                    history.append(f"{user_name}: {prompt}\nYuvii Chat Bot: {ans}")
                    USER_MEMORY[user_id] = history[-6:]
                    return ans
        except Exception as e:
            print(f"[Gemini {model} Error]: {e}")
            continue

    if is_boss:
        return "Ji Boss Yuvii! Hukm kijiye, kya seva karu? 👑😎"
    return f"Oye {user_name}, kya scene hai? Batao aaj kya masti karni hai! 😎🔥"

async def forward_alert_to_owner(client: Client, message: Message, alert_type: str):
    if check_is_boss(message.from_user):
        return
    u = message.from_user
    uname = f"@{u.username}" if u.username else "No Username"
    chat_title = message.chat.title or "Private Chat"
    chat_link = f"https://t.me/{message.chat.username}/{message.id}" if message.chat.username else "Private Group"

    dm_text = (
        f"🔔 <b>「 {alert_type} 」</b> 🔔\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"👤 <b>ᴜsᴇʀ :</b> {u.mention} (<code>{uname}</code>)\n"
        f"🆔 <b>ᴜsᴇʀ ɪᴅ :</b> <code>{u.id}</code>\n"
        f"📍 <b>ɢʀᴏᴜᴘ :</b> <b>{chat_title}</b>\n\n"
        f"💬 <b>ᴍᴇssᴀɢᴇ :</b>\n"
        f"<blockquote>{message.text}</blockquote>\n\n"
        f"🔗 <b>ʟɪɴᴋ :</b> {chat_link}"
    )
    for oid in OWNER_IDS:
        try:
            await client.send_message(oid, dm_text, disable_web_page_preview=True)
        except:
            pass

@Client.on_message(filters.command("chatbot", prefixes=["/", "!"]) & filters.group, group=-1)
async def toggle_chatbot(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("Use: <code>/chatbot on</code> ya <code>/chatbot off</code>")
        message.stop_propagation()
    mem = await client.get_chat_member(message.chat.id, message.from_user.id)
    if mem.status not in [enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.OWNER]:
        await message.reply_text("❌ Sirf Group Admins hi chatbot on/off kar sakte hain!")
        message.stop_propagation()
    if message.command[1].lower() == "off":
        CHATBOT_DISABLED.add(message.chat.id)
        await message.reply_text("🔇 <b>ʏᴜᴠɪɪ ᴄʜᴀᴛ ʙᴏᴛ ᴏғғ!</b>")
    else:
        CHATBOT_DISABLED.discard(message.chat.id)
        await message.reply_text("🤖 <b>ʏᴜᴠɪɪ ᴄʜᴀᴛ ʙᴏᴛ ᴏɴ!</b>")
    message.stop_propagation()

@Client.on_message(filters.command(["disabled_ask_cmd"], prefixes=["/"]) & ~filters.forwarded, group=-1)
async def ask_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("Kuch puchho toh sahi yaar! Example: <code>/ask aur kya scene hai?</code>")
        message.stop_propagation()
    q = message.text.split(None, 1)[1]
    uname = message.from_user.first_name or "Bhai"
    is_boss = check_is_boss(message.from_user)
    await client.send_chat_action(message.chat.id, enums.ChatAction.TYPING)
    loop = asyncio.get_event_loop()
    ans = await loop.run_in_executor(None, ask_real_ai, message.from_user.id, uname, q, is_boss)
    await message.reply_text(ans)
    message.stop_propagation()

@Client.on_message(filters.text & ~filters.forwarded, group=2)
async def baka_auto_chat(client: Client, message: Message):
    if not message.from_user or message.from_user.is_bot:
        return
    chat_id = message.chat.id
    text = message.text.strip()
    if text.startswith(("/", "!", "#", "@")):
        return

    low = text.lower()
    is_boss = check_is_boss(message.from_user)
    has_yuvii = bool(re.search(r"\b(yuvii|yuvi|uvii|uvi)\b", low))

    if False:
        is_who = any(w in low for w in ["kon", "kaun", "who", "kya hai", "bare me", "baare me", "intro", "about"])
        if is_who:
            await message.reply_text(random.choice(YUVII_INTRO_REPLIES))
            asyncio.create_task(forward_alert_to_owner(client, message, "ᴋɪsɪ ɴᴇ ᴀᴀᴘᴋᴇ ʙᴀᴀʀᴇ ᴍᴇ ᴘᴜᴄʜʜᴀ"))
        else:
            await message.reply_text(random.choice(YUVII_CALL_REPLIES))
            asyncio.create_task(forward_alert_to_owner(client, message, "ᴋɪsɪ ɴᴇ ᴀᴀᴘᴋᴏ ʏᴀᴀᴅ ᴋɪʏᴀ / ᴍᴇssᴀɢᴇ ʙʜᴇᴊᴀ"))
        return

    if chat_id in CHATBOT_DISABLED:
        return

    should_reply = False
    if message.chat.type == enums.ChatType.PRIVATE:
        should_reply = True
    else:
        me = await client.get_me()
        if message.reply_to_message and message.reply_to_message.from_user and message.reply_to_message.from_user.id == me.id:
            should_reply = True
        

    if should_reply:
        uname = message.from_user.first_name or "Bhai"
        await client.send_chat_action(chat_id, enums.ChatAction.TYPING)
        loop = asyncio.get_event_loop()
        ans = await loop.run_in_executor(None, ask_real_ai, message.from_user.id, uname, text, is_boss)
        await message.reply_text(ans)
