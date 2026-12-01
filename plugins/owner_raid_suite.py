import re
import asyncio
from pyrogram import Client, filters, enums
from pyrogram.types import Message

OWNER_ID = 8790453568
SPAM_ACTIVE = {}
RAID_SHIELD_CHATS = set()

def to_sc(text: str) -> str:
    normal = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    sc = "ᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢ"
    return text.translate(str.maketrans(normal, sc))

# 1. /spam [count 1-30] [text] — Owner-Only Message Repeater
@Client.on_message(filters.command(["spam", "repeat"], prefixes=["/", "!"]) & ~filters.forwarded, group=-5)
async def owner_spam_cmd(client: Client, message: Message):
    if not message.from_user or message.from_user.id != OWNER_ID:
        await message.reply_text(f"🚫 <b>{to_sc('access denied! owner only command')}</b> 👑")
        message.stop_propagation()

    if len(message.command) < 3 or not message.command[1].isdigit():
        await message.reply_text(f"⚡ <b>{to_sc('usage')}:</b> <code>/spam 10 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ᴏɴ ᴛᴏᴘ 👑</code>")
        message.stop_propagation()

    count = max(1, min(30, int(message.command[1])))
    msg_text = message.text.split(None, 2)[2]
    cid = message.chat.id
    SPAM_ACTIVE[cid] = True

    try:
        await message.delete()
    except Exception:
        pass

    for _ in range(count):
        if not SPAM_ACTIVE.get(cid):
            break
        await client.send_message(cid, msg_text)
        await asyncio.sleep(0.45)

    SPAM_ACTIVE[cid] = False
    message.stop_propagation()

# 2. /stopspam — Owner-Only Instant Stop
@Client.on_message(filters.command(["stopspam", "cancelspam"], prefixes=["/", "!"]) & ~filters.forwarded, group=-5)
async def stop_spam_cmd(client: Client, message: Message):
    if not message.from_user or message.from_user.id != OWNER_ID:
        return
    SPAM_ACTIVE[message.chat.id] = False
    await message.reply_text(f"🛑 <b>{to_sc('spam sequence stopped!')}</b>")
    message.stop_propagation()

# 3. /raid on/off — Owner-Only Group Lockdown / Anti-Raid Shield
@Client.on_message(filters.command(["raid", "lockdown"], prefixes=["/", "!"]) & filters.group, group=-5)
async def raid_shield_cmd(client: Client, message: Message):
    if not message.from_user or message.from_user.id != OWNER_ID:
        await message.reply_text(f"🚫 <b>{to_sc('owner only security shield!')}</b>")
        message.stop_propagation()

    mode = message.command[1].lower() if len(message.command) > 1 else "on"
    if mode == "off":
        RAID_SHIELD_CHATS.discard(message.chat.id)
        await message.reply_text(f"🔓 <b>「 {to_sc('raid lockdown disabled')} 」</b>\n<i>{to_sc('normal chat resumed.')}</i>")
    else:
        RAID_SHIELD_CHATS.add(message.chat.id)
        await message.reply_text(
            f"🛡️ <b>「 {to_sc('yuvii raid lockdown active')} 」</b> 👑\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🚫 <i>{to_sc('all non-admin messages & new joins are blocked!')}</i>"
        )
    message.stop_propagation()

@Client.on_message(filters.group & ~filters.forwarded, group=-1)
async def enforce_raid_lockdown(client: Client, message: Message):
    if message.chat.id not in RAID_SHIELD_CHATS or not message.from_user:
        return
    if message.from_user.id == OWNER_ID:
        return
    try:
        mem = await client.get_chat_member(message.chat.id, message.from_user.id)
        if mem.status not in [enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.OWNER]:
            await message.delete()
    except Exception:
        pass

# 4. /purge (Reply to start message) — Owner-Only Bulk Message Cleaner
@Client.on_message(filters.command(["purge", "delall"], prefixes=["/", "!"]) & filters.group, group=-5)
async def owner_purge_cmd(client: Client, message: Message):
    if not message.from_user or message.from_user.id != OWNER_ID:
        await message.reply_text(f"🚫 <b>{to_sc('owner only command!')}</b>")
        message.stop_propagation()
    if not message.reply_to_message:
        await message.reply_text(f"🧹 <b>{to_sc('reply to a message to purge everything below it!')}</b>")
        message.stop_propagation()

    start_id = message.reply_to_message.id
    end_id = message.id
    msg_ids = list(range(start_id, end_id + 1))
    deleted = 0
    for i in range(0, len(msg_ids), 100):
        try:
            await client.delete_messages(message.chat.id, msg_ids[i:i+100])
            deleted += len(msg_ids[i:i+100])
        except Exception:
            pass
    done = await client.send_message(message.chat.id, f"🧹 <b>{to_sc('purged')} <code>{deleted}</code> {to_sc('messages!')}</b>")
    await asyncio.sleep(3)
    try:
        await done.delete()
    except Exception:
        pass
    message.stop_propagation()

# 5. /banprank [@user or reply] — Owner-Only Realistic Terminal Ban Simulation Prank
@Client.on_message(filters.command(["banprank", "nukeprank", "terminate"], prefixes=["/", "!"]) & ~filters.forwarded, group=-5)
async def ban_prank_cmd(client: Client, message: Message):
    if not message.from_user or message.from_user.id != OWNER_ID:
        await message.reply_text(f"🚫 <b>{to_sc('owner only command!')}</b>")
        message.stop_propagation()

    target = message.command[1] if len(message.command) > 1 else (
        message.reply_to_message.from_user.mention if (message.reply_to_message and message.reply_to_message.from_user) else "@target"
    )
    st = await message.reply_text(f"☣️ <code>[15%] {to_sc('connecting to yuvii royal node for')} {target}...</code>")
    frames = [
        f"⚡ <code>[48%] {to_sc('scanning target entity & active sessions...')}</code>",
        f"🔥 <code>[82%] {to_sc('executing royal strike protocol...')}</code>",
        (
            f"💀 <b>「 {to_sc('target neutralized • simulation')} 」</b> 👑\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🎯 <b>{to_sc('target')} :</b> {target}\n"
            f"🛡️ <b>{to_sc('authority')} :</b> <code>ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ (@THAKUR_YUVII)</code>\n"
            f"📌 <b>{to_sc('status')} :</b> <code>{to_sc('prank strike completed')}</code> 😎\n\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>"
        )
    ]
    for f_txt in frames:
        await asyncio.sleep(1.2)
        try:
            await st.edit_text(f_txt)
        except Exception:
            break
    message.stop_propagation()
