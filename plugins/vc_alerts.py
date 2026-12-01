import random
from pyrogram import Client, filters
from pyrogram.types import Message

VC_START_QUOTES = [
    "ᴍᴇʜғɪʟ sᴀᴊ ᴄʜᴜᴋɪ ʜᴀɪ! ᴊᴀʟᴅɪ sᴇ ᴠᴄ ᴀᴀ ᴊᴀᴏ, ɢᴀᴀɴᴇ ᴀᴜʀ ʙᴀᴀᴛᴏɴ ᴋᴀ ᴅᴀᴜʀ sʜᴜʀᴜ ʜᴏ ɢᴀʏᴀ ʜᴀɪ! 🥂🔥",
    "ɢʀᴏᴜᴘ ᴋɪ ʀᴀᴜɴᴀǫ ᴡᴀᴘᴀs ᴀᴀ ɢᴀʏɪ! ʜᴇᴀᴅᴘʜᴏɴᴇs ʟᴀɢᴀᴏ ᴀᴜʀ ᴠᴄ ᴍᴇ ᴇɴᴛʀʏ ᴍᴀᴀʀᴏ! 🎧⚡",
    "ɴᴏɴ-sᴛᴏᴘ ᴍᴀsᴛɪ ᴀᴜʀ ʜᴅ ᴍᴜsɪᴄ ᴋᴀ ᴛɪᴍᴇ ʜᴏ ɢᴀʏᴀ — sᴀʙ ʟᴏɢ ᴠᴄ ᴊᴏɪɴ ᴋᴀʀᴏ! 🚀🎶"
]

VC_INVITE_QUOTES = [
    "ʙɪɴᴀ ᴛᴜᴍʜᴀʀᴇ ᴍᴇʜғɪʟ ᴀᴅʜᴜʀɪ ʟᴀɢ ʀᴀʜɪ ʜᴀɪ, ᴊᴀʟᴅɪ ᴀᴀ ᴊᴀᴏ ᴠᴄ ᴍᴇ! ✨🎧",
    "ᴠɪᴘ ɪɴᴠɪᴛᴀᴛɪᴏɴ ᴀᴀʏᴀ ʜᴀɪ! ᴅᴇʀ ᴍᴀᴛ ᴋᴀʀᴏ, ғᴀᴛᴀғᴀᴛ ᴠᴄ ᴊᴏɪɴ ᴋᴀʀᴏ! 🔥🥂",
    "sᴀʙ ʟᴏɢ ᴠᴄ ᴍᴇ ɪɴᴛᴇᴢᴀᴀʀ ᴋᴀʀ ʀᴀʜᴇ ʜᴀɪɴ — ᴀᴀ ᴊᴀᴏ ᴍᴀsᴛɪ ᴋᴀʀᴛᴇ ʜᴀɪɴ! 💫🎙️"
]

def fmt_call_time(sec):
    if not sec:
        return "ᴋᴜᴄʜ ᴘᴀʟ"
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    if h > 0:
        return f"{h}h {m}m {s}s"
    if m > 0:
        return f"{m}m {s}s"
    return f"{s}s"

@Client.on_message(filters.video_chat_started & filters.group, group=-2)
async def royal_vc_started(client: Client, message: Message):
    starter = message.from_user.mention if message.from_user else "Admin"
    quote = random.choice(VC_START_QUOTES)
    await message.reply_text(
        f"🎙️ <b>「 ʟɪᴠᴇ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ ᴏɴ 」</b> 🎙️\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"👑 <b>ʜᴏsᴛ :</b> {starter}\n"
        f"📍 <b>ɢʀᴏᴜᴘ :</b> <b>{message.chat.title}</b>\n\n"
        f"🔥 <i>{quote}</i>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>"
    )
    message.stop_propagation()

@Client.on_message(filters.video_chat_ended & filters.group, group=-2)
async def royal_vc_ended(client: Client, message: Message):
    dur = fmt_call_time(message.video_chat_ended.duration if message.video_chat_ended else 0)
    await message.reply_text(
        f"📴 <b>「 ᴠᴏɪᴄᴇ ᴄʜᴀᴛ ᴄʟᴏsᴇᴅ 」</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"⏱️ <b>ᴛᴏᴛᴀʟ ᴅᴜʀᴀᴛɪᴏɴ :</b> <code>{dur}</code>\n\n"
        f"🥀 <i>ʙᴀʜᴜᴛ sʜᴀᴀɴᴅᴀᴀʀ ᴍᴇʜғɪʟ ʀᴀʜɪ! ᴊᴀʟᴅ ʜɪ ғɪʀ ᴍɪʟᴇɴɢᴇ ᴀɢʟᴇ ᴠᴄ ᴍᴇ!</i> ✨"
    )
    message.stop_propagation()

@Client.on_message(filters.video_chat_members_invited & filters.group, group=-2)
async def royal_vc_invited(client: Client, message: Message):
    inviter = message.from_user.mention if message.from_user else "Someone"
    users = message.video_chat_members_invited.users if message.video_chat_members_invited else []
    invited_list = " • ".join([u.mention for u in users]) if users else "Friends"
    quote = random.choice(VC_INVITE_QUOTES)
    await message.reply_text(
        f"💌 <b>「 ʀᴏʏᴀʟ ᴠᴄ ɪɴᴠɪᴛᴀᴛɪᴏɴ 」</b> 💌\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"⚡ <b>ɪɴᴠɪᴛᴇᴅ ʙʏ :</b> {inviter}\n"
        f"🎯 <b>ɢᴜᴇsᴛs :</b> {invited_list}\n\n"
        f"🎧 <i>{quote}</i>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>"
    )
    message.stop_propagation()


@Client.on_message(filters.command(["owner", "dev", "yuvii"], prefixes=["/", "!"]) & ~filters.forwarded, group=-2)
async def royal_owner_card(client: Client, message: Message):
    await message.reply_text(
        "👑 <b>「 ʀᴏʏᴀʟ ᴏᴡɴᴇʀ & ᴄʀᴇᴀᴛᴏʀ 」</b> 👑\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        "🦁 <b>ɴᴀᴍᴇ :</b> <b>ᥫ᭡ ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ❄️</b>\n"
        "🆔 <b>ᴜsᴇʀɴᴀᴍᴇ :</b> @THAKUR_YUVII\n"
        "⚡ <b>ʙᴏᴛ ᴇᴅɪᴛɪᴏɴ :</b> <code>ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ᴜʟᴛʀᴀ ᴠɪᴘ 2.0</code>\n\n"
        "🔥 <i>ᴀɴᴅᴀᴀᴢ ᴀʟᴀɢ, ᴘᴇʜᴄʜᴀᴀɴ ᴀʟᴀɢ — ᴛᴇᴄʜ & ᴍᴜsɪᴄ ᴋɪɴɢ!</i>\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>"
    )
    message.stop_propagation()
