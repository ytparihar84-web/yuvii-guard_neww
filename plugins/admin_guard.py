import asyncio
from pyrogram import Client, filters, enums
from pyrogram.types import Message
from pyrogram.errors import FloodWait

OWNER_IDS = {8790453568}
TAGGING_ACTIVE = set()

ADMIN_ONLY_CMDS = [
    # TagAll
    "tagall", "all", "mentionall", "stoptag",
    # VC Controls (Skip, Stop, Pause, etc.)
    "skip", "stop", "end", "pause", "resume", "loop", "speed", "leave", "join", "cplay",
    # Moderation & Group Controls
    "ban", "unban", "mute", "unmute", "kick", "warn", "unwarn", "warns",
    "purge", "del", "pin", "unpin", "lock", "unlock", "settag", "fsub",
    "setrules", "filter", "stopfilter", "clear", "save", "chatbot", "antiedit"
]

async def check_is_admin(client: Client, chat_id: int, user_id: int) -> bool:
    if user_id in OWNER_IDS:
        return True
    try:
        mem = await client.get_chat_member(chat_id, user_id)
        return mem.status in [enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.OWNER]
    except:
        return False

# 1. Global Admin Gatekeeper (Blocks non-admins from VC controls, Ban/Mute/Purge & TagAll)
@Client.on_message(filters.command(ADMIN_ONLY_CMDS, prefixes=["/", "!", "@"]) & filters.group, group=-3)
async def strict_admin_gatekeeper(client: Client, message: Message):
    if not message.from_user:
        message.stop_propagation()
    if not await check_is_admin(client, message.chat.id, message.from_user.id):
        cmd = message.command[0].lower()
        await message.reply_text(
            f"🚫 <b>ᴀᴄᴄᴇss ᴅᴇɴɪᴇᴅ!</b>\n\n"
            f"🔐 <code>/{cmd}</code> command sirf <b>Group Admins</b> hi use kar sakte hain!"
        )
        message.stop_propagation()

# 2. Admin-Only Tag All Command (/tagall, /all, @all)
@Client.on_message(filters.command(["tagall", "all", "mentionall"], prefixes=["/", "!", "@"]) & filters.group, group=-2)
async def admin_tagall_cmd(client: Client, message: Message):
    chat_id = message.chat.id
    if chat_id in TAGGING_ACTIVE:
        await message.reply_text("⏳ Tagging pehle se chal rahi hai! Rokne ke liye <code>/stoptag</code> likhein.")
        message.stop_propagation()

    custom_text = ""
    if len(message.command) > 1:
        custom_text = message.text.split(None, 1)[1]
    elif message.reply_to_message:
        custom_text = message.reply_to_message.text or message.reply_to_message.caption or "📢 Sab log jaldi online aao!"
    else:
        custom_text = "📢 <b>ᴀᴛᴛᴇɴᴛɪᴏɴ ᴇᴠᴇʀʏᴏɴᴇ!</b> Jaldi chat me aao!"

    TAGGING_ACTIVE.add(chat_id)
    status_msg = await message.reply_text("📣 <b>ᴛᴀɢɢɪɴɢ ᴀʟʟ ᴍᴇᴍʙᴇʀs...</b>\n<i>Rokne ke liye <code>/stoptag</code> likhein.</i>")

    try:
        members = []
        async for m in client.get_chat_members(chat_id):
            if not m.user.is_bot and not m.user.is_deleted:
                members.append(m.user)

        chunk_size = 5
        for i in range(0, len(members), chunk_size):
            if chat_id not in TAGGING_ACTIVE:
                break
            batch = members[i:i + chunk_size]
            mentions = " ".join([f"<a href='tg://user?id={u.id}'>• {u.first_name}</a>" for u in batch])
            tag_msg = (
                f"📢 <b>{custom_text}</b>\n\n"
                f"{mentions}\n\n"
                f"👑 <i>ᴛᴀɢɢᴇᴅ ʙʏ : {message.from_user.mention}</i>"
            )
            try:
                await client.send_message(chat_id, tag_msg)
                await asyncio.sleep(1.8)
            except FloodWait as fw:
                await asyncio.sleep(fw.value + 1)
            except:
                continue

        if chat_id in TAGGING_ACTIVE:
            await status_msg.edit_text(f"✅ <b>ᴛᴀɢ ᴀʟʟ ᴄᴏᴍᴘʟᴇᴛᴇᴅ!</b> ({len(members)} members tagged)")
        else:
            await status_msg.edit_text("🛑 <b>ᴛᴀɢ ᴀʟʟ sᴛᴏᴘᴘᴇᴅ ʙʏ ᴀᴅᴍɪɴ!</b>")
    finally:
        TAGGING_ACTIVE.discard(chat_id)

    message.stop_propagation()

# 3. Stop Tagging Command (/stoptag)
@Client.on_message(filters.command("stoptag", prefixes=["/", "!"]) & filters.group, group=-2)
async def stop_tagall_cmd(client: Client, message: Message):
    chat_id = message.chat.id
    if chat_id in TAGGING_ACTIVE:
        TAGGING_ACTIVE.discard(chat_id)
        await message.reply_text("🛑 <b>ᴛᴀɢɢɪɴɢ ʀᴏᴋ ᴅɪ ɢᴀʏɪ ʜᴀɪ!</b>")
    else:
        await message.reply_text("ℹ️ Abhi koi tagging nahi chal rahi hai.")
    message.stop_propagation()
