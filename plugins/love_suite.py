import os
import json
import random
from datetime import datetime
from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

LOVE_DB = "love_data.json"
PROPOSALS = {}

def load_love():
    if os.path.exists(LOVE_DB):
        try:
            with open(LOVE_DB, "r") as f:
                return json.load(f)
        except:
            pass
    return {"marriages": {}}

def save_love(data):
    with open(LOVE_DB, "w") as f:
        json.dump(data, f, indent=2)

SHAYARIS = [
    "ᴛᴇʀɪ ᴍᴜsᴋᴜʀᴀʜᴀᴛ sᴇ ʜɪ ᴍᴇʀɪ ᴘᴇʜᴄʜᴀᴀɴ ʜᴀɪ,\nᴛᴜ ʜɪ ᴍᴇʀᴀ ᴅɪʟ ᴀᴜʀ ᴛᴜ ʜɪ ᴍᴇʀɪ ᴊᴀᴀɴ ʜᴀɪ! ❤️✨",
    "ʜᴀᴢᴀᴀʀᴏɴ ᴍᴇʜғɪʟᴇɪɴ ʜᴀɪɴ ᴘᴀʀ ᴛᴇʀᴇ ʙɪɴᴀ ᴀᴅʜᴜʀᴀ ʜᴜ,\nᴛᴜ ᴍɪʟ ᴊᴀʏᴇ ᴛᴏʜ ᴍᴀɪɴ ɪs ᴊᴀʜᴀᴀɴ ᴍᴇ ᴘᴏᴏʀᴀ ʜᴜ! 🥀💫",
    "ɴᴀ ᴄʜᴀʜɪʏᴇ ᴋᴏɪ ᴀᴜʀ ɪs ᴅᴜɴɪʏᴀ ᴍᴇ ᴍᴜᴊʜᴇ,\nʙᴀs ʜᴀʀ ᴊᴀɴᴀᴍ ᴍᴇ ᴛᴇʀᴀ ʜɪ sᴀᴀᴛʜ ᴍɪʟᴇ! 💍❤️",
    "ᴀᴀɴᴋʜᴏɴ ᴍᴇ ᴛᴇʀᴀ ʜɪ ᴄʜᴇʜʀᴀ ʙᴀsᴀ ʀᴇʜᴛᴀ ʜᴀɪ,\nʏᴇ ᴅɪʟ ʜᴀʀ ᴘᴀʟ ʙᴀs ᴛᴇʀᴀ ʜɪ ɴᴀᴀᴍ ʟᴇᴛᴀ ʜᴀɪ! 💘🌹"
]

PICKUP_LINES = [
    "ᴋʏᴀ ᴛᴜᴍʜᴀʀᴇ ᴘᴀᴀs ᴍᴀᴘ ʜᴀɪ? ᴋʏᴜɴᴋɪ ᴍᴀɪɴ ᴛᴜᴍʜᴀʀɪ ᴀᴀɴᴋʜᴏɴ ᴍᴇ ᴋʜᴏ ɢᴀʏᴀ ʜᴜ! 👀✨",
    "ᴀɢᴀʀ ᴋʜᴜʙsᴜʀᴛɪ ᴇᴋ ᴊᴜʀᴍ ʜᴏᴛɪ, ᴛᴏʜ ᴛᴜᴍʜᴇɪɴ ᴜᴍʀ-ǫᴀɪᴅ ᴋɪ sᴀᴢᴀ ᴍɪʟᴛɪ! 😍🔥",
    "ᴛᴜᴍ ɢᴏᴏɢʟᴇ ʜᴏ ᴋʏᴀ? ᴋʏᴜɴᴋɪ ᴊᴏ ʙʜɪ ᴍᴀɪɴ ᴅʜᴏᴏɴᴅʜ ʀᴀʜᴀ ᴛʜᴀ ᴡᴏ sᴀʙ ᴛᴜᴍᴍᴇ ᴍɪʟ ɢᴀʏᴀ! 💫❤️",
    "ᴍᴇʀᴀ ᴘʜᴏɴᴇ ᴋʜᴀʀᴀʙ ʜᴏ ɢᴀʏᴀ ʜᴀɪ, ɪsᴍᴇ ᴛᴜᴍʜᴀʀᴀ ɴᴜᴍʙᴇʀ ɴᴀʜɪ ʜᴀɪ! 📱😉"
]

# 1. /love - Main Love & Romance Menu
@Client.on_message(filters.command("love", prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def love_menu_cmd(client: Client, message: Message):
    txt = (
        "💖 <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ✘ ʀᴏʏᴀʟ ʟᴏᴠᴇ & ᴄᴏᴜᴘʟᴇ ᴢᴏɴᴇ 」</b> 💖\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        "💍 <b>1. sʜᴀᴀᴅɪ & ʀᴇʟᴀᴛɪᴏɴsʜɪᴘ :</b>\n"
        "➻ <code>/marry</code> (ʀᴇᴘʟʏ) — ᴀᴄᴄᴇᴘᴛ/ʀᴇᴊᴇᴄᴛ ʙᴜᴛᴛᴏɴ ᴋᴇ sᴀᴀᴛʜ sʜᴀᴀᴅɪ ᴘʀᴏᴘᴏsᴀʟ!\n"
        "➻ <code>/partner</code> — ᴀᴘɴᴀ ʏᴀ ᴅᴏsᴛ ᴋᴀ ᴘᴀʀᴛɴᴇʀ ᴄʜᴇᴄᴋ ᴋᴀʀᴇɪɴ\n"
        "➻ <code>/divorce</code> — sʜᴀᴀᴅɪ ᴛᴏᴅɴᴇ (ʙʀᴇᴀᴋᴜᴘ) ᴋᴇ ʟɪʏᴇ\n\n"
        "💘 <b>2. ʟᴏᴠᴇ ᴍᴇᴛᴇʀ & ᴊᴏᴅɪ :</b>\n"
        "➻ <code>/ship</code> (ʀᴇᴘʟʏ) — ʟᴏᴠᴇ % ᴍᴇᴛᴇʀ & ᴄᴏᴜᴘʟᴇ ɴᴀᴍᴇ\n"
        "➻ <code>/couples</code> — ɢʀᴏᴜᴘ ᴋɪ ʀᴀɴᴅᴏᴍ ᴊᴏᴅɪ ᴏғ ᴛʜᴇ ᴅᴀʏ\n"
        "➻ <code>/crush</code> (ʀᴇᴘʟʏ) — sᴇᴄʀᴇᴛ ᴄʀᴜsʜ % ᴀᴜʀ ғᴜᴛᴜʀᴇ\n\n"
        "🤗 <b>3. ᴄᴜᴛᴇ ʀᴏᴍᴀɴᴛɪᴄ ᴀᴄᴛɪᴏɴs (ʀᴇᴘʟʏ) :</b>\n"
        "➻ <code>/propose</code> — ғɪʟᴍʏ ᴀɴᴅᴀᴀᴢ ᴍᴇ ᴘʀᴏᴘᴏsᴇ ᴋᴀʀᴇɪɴ\n"
        "➻ <code>/rose</code> — ʀᴇᴅ ʀᴏsᴇ ᴀᴜʀ sʜᴀʏᴀʀɪ ʙʜᴇᴊᴇɪɴ\n"
        "➻ <code>/hug</code> | <code>/kiss</code> | <code>/pat</code> | <code>/bite</code> | <code>/slap</code>\n\n"
        "🥀 <b>4. sʜᴀʏᴀʀɪ & ɪᴍᴘʀᴇss :</b>\n"
        "➻ <code>/shayari</code> — ʀᴏᴍᴀɴᴛɪᴄ ʜɪɴᴅɪ sʜᴀʏᴀʀɪ\n"
        "➻ <code>/pickup</code> — ᴄʟᴀssʏ ᴘɪᴄᴋᴜᴘ ʟɪɴᴇs\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>"
    )
    await message.reply_text(txt)
    message.stop_propagation()

# 2. /marry - Interactive Accept/Reject Proposal
@Client.on_message(filters.command("marry", prefixes=["/", "!"]) & filters.group, group=-1)
async def marry_proposal(client: Client, message: Message):
    if not message.reply_to_message or not message.reply_to_message.from_user:
        await message.reply_text("💍 Kisi ke message ko reply karke <code>/marry</code> likhein!")
        message.stop_propagation()

    groom = message.from_user
    bride = message.reply_to_message.from_user
    if groom.id == bride.id:
        await message.reply_text("😂 Khud se hi shaadi karoge kya bhai?")
        message.stop_propagation()
    if bride.is_bot:
        await message.reply_text("🤖 Bot se shaadi nahi ho sakti, kisi insaan ko propose karo!")
        message.stop_propagation()

    db = load_love()
    if str(groom.id) in db["marriages"]:
        p = db["marriages"][str(groom.id)]
        await message.reply_text(f"⚠️ Aap pehle se <b>{p['partner_name']}</b> ke saath married hain! Pehle <code>/divorce</code> karein.")
        message.stop_propagation()
    if str(bride.id) in db["marriages"]:
        p = db["marriages"][str(bride.id)]
        await message.reply_text(f"⚠️ {bride.mention} pehle se <b>{p['partner_name']}</b> ke saath married hain!")
        message.stop_propagation()

    pid = f"{groom.id}_{bride.id}_{random.randint(100,999)}"
    PROPOSALS[pid] = {
        "groom_id": groom.id, "groom_mention": groom.mention, "groom_name": groom.first_name,
        "bride_id": bride.id, "bride_mention": bride.mention, "bride_name": bride.first_name
    }
    btn = InlineKeyboardMarkup([[
        InlineKeyboardButton("💍 ᴀᴄᴄᴇᴘᴛ ᴘʀᴏᴘᴏsᴀʟ ❤️", callback_data=f"mry_acc_{pid}"),
        InlineKeyboardButton("💔 ʀᴇᴊᴇᴄᴛ", callback_data=f"mry_rej_{pid}")
    ]])
    await message.reply_text(
        f"🌹 <b>「 ʀᴏʏᴀʟ ᴍᴀʀʀɪᴀɢᴇ ᴘʀᴏᴘᴏsᴀʟ 」</b> 🌹\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"✨ {groom.mention} ɴᴇ {bride.mention} ᴋᴏ ɢʜᴜᴛɴᴏ ᴘᴀʀ ʙᴀɪᴛʜ ᴋᴀʀ <b>sʜᴀᴀᴅɪ ᴋᴇ ʟɪʏᴇ ᴘʀᴏᴘᴏsᴇ</b> ᴋɪʏᴀ ʜᴀɪ! 💍\n\n"
        f"💌 <i>\"ᴋʏᴀ ᴀᴀᴘ ᴍᴇʀɪ ᴢɪɴᴅᴀɢɪ ᴋɪ ʜᴜᴍsᴀғᴀʀ ʙᴀɴᴏɢɪ ᴀᴜʀ ʜᴀᴍᴇsʜᴀ ᴍᴇʀᴀ sᴀᴀᴛʜ ᴅᴏɢɪ?\"</i>\n\n"
        f"👇 <b>{bride.first_name}</b>, ɴɪᴄʜᴇ ʙᴜᴛᴛᴏɴ ᴅᴀʙᴀ ᴋᴀʀ ᴀᴘɴᴀ ғᴀɪsʟᴀ sᴜɴᴀʏᴇɪɴ:",
        reply_markup=btn
    )
    message.stop_propagation()

@Client.on_callback_query(filters.regex("^mry_(acc|rej)_"))
async def marry_callback(client: Client, query: CallbackQuery):
    parts = query.data.split("_", 2)
    action, pid = parts[1], parts[2]
    data = PROPOSALS.get(pid)
    if not data:
        return await query.answer("⏳ Ye proposal expire ho chuka hai!", show_alert=True)
    if query.from_user.id != data["bride_id"]:
        return await query.answer(f"🚫 Ye proposal sirf {data['bride_name']} ke liye hai!", show_alert=True)

    PROPOSALS.pop(pid, None)
    if action == "rej":
        await query.message.edit_text(
            f"💔 <b>ᴘʀᴏᴘᴏsᴀʟ ʀᴇᴊᴇᴄᴛᴇᴅ!</b> 💔\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"😢 {data['bride_mention']} ɴᴇ {data['groom_mention']} ᴋᴀ sʜᴀᴀᴅɪ ᴋᴀ ᴘʀᴏᴘᴏsᴀʟ ᴛʜᴜᴋʀᴀ ᴅɪʏᴀ!"
        )
    else:
        today = datetime.now().strftime("%d %B %Y")
        cname = data["groom_name"][:3] + data["bride_name"][-3:]
        db = load_love()
        db["marriages"][str(data["groom_id"])] = {"partner_id": data["bride_id"], "partner_name": data["bride_name"], "date": today}
        db["marriages"][str(data["bride_id"])] = {"partner_id": data["groom_id"], "partner_name": data["groom_name"], "date": today}
        save_love(db)
        await query.message.edit_text(
            f"🎊 <b>「 ᴏғғɪᴄɪᴀʟ sʜᴀᴀᴅɪ ᴄᴇʀᴛɪғɪᴄᴀᴛᴇ 」</b> 🎊\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🥁 <i>ʙᴀɴᴅ-ʙᴀᴀᴊᴀ ᴀᴜʀ sʜᴇʜɴᴀɪʏᴏɴ ᴋᴇ sᴀᴀᴛʜ ᴍᴜʙᴀʀᴀᴋ ʜᴏ!</i> 🎺✨\n\n"
            f"🤵 <b>ᴘᴀᴛɪ (ɢʀᴏᴏᴍ) :</b> {data['groom_mention']}\n"
            f"👰 <b>ᴘᴀᴛɴɪ (ʙʀɪᴅᴇ) :</b> {data['bride_mention']}\n\n"
            f"💞 <b>ᴄᴏᴜᴘʟᴇ ɴᴀᴍᴇ :</b> <code>{cname}</code>\n"
            f"📅 <b>sʜᴀᴀᴅɪ ᴅᴀᴛᴇ :</b> <code>{today}</code>\n\n"
            f"🔥 <b>ᴀᴀᴊ sᴇ ᴀᴀᴘ ᴅᴏɴᴏ ᴘᴀᴛɪ-ᴘᴀᴛɴɪ ʜᴜᴇ!</b>\n"
            f"<i>sᴀᴀᴛ ᴘʜᴇʀᴇ ᴘᴏᴏʀᴇ ʜᴜᴇ — ᴀʙ ᴊᴀɴᴀᴍ-ᴊᴀɴᴀᴍ ᴛᴀᴋ sᴀᴀᴛʜ ɴɪʙʜᴀɴᴀ ʜᴀɪ! 🥂❤️</i>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━</code>"
        )

# 3. /partner & /divorce
@Client.on_message(filters.command(["partner", "wife", "husband"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def partner_cmd(client: Client, message: Message):
    user = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    db = load_love()
    info = db["marriages"].get(str(user.id))
    if not info:
        await message.reply_text(f"💔 {user.mention} abhi single hain! Kisi ko reply karke <code>/marry</code> karein.")
    else:
        await message.reply_text(
            f"💑 <b>ʀᴇʟᴀᴛɪᴏɴsʜɪᴘ sᴛᴀᴛᴜs :</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"👤 <b>ᴜsᴇʀ :</b> {user.mention}\n"
            f"💍 <b>ᴘᴀʀᴛɴᴇʀ :</b> <b>{info['partner_name']}</b>\n"
            f"📅 <b>ᴍᴀʀʀɪᴇᴅ sɪɴᴄᴇ :</b> <code>{info['date']}</code> ❤️"
        )
    message.stop_propagation()

@Client.on_message(filters.command("divorce", prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def divorce_cmd(client: Client, message: Message):
    uid = str(message.from_user.id)
    db = load_love()
    if uid not in db["marriages"]:
        await message.reply_text("😂 Aapki toh abhi shaadi hi nahi hui hai, divorce kisse loge?")
    else:
        pid = str(db["marriages"][uid]["partner_id"])
        pname = db["marriages"][uid]["partner_name"]
        db["marriages"].pop(uid, None)
        db["marriages"].pop(pid, None)
        save_love(db)
        await message.reply_text(f"💔 <b>ᴅɪᴠᴏʀᴄᴇ ᴄᴏᴍᴘʟᴇᴛᴇᴅ!</b>\n\n{message.from_user.mention} aur <b>{pname}</b> ka rishta aaj khatam hua. Ab dono azaad hain!")
    message.stop_propagation()

# 4. Romantic Actions: /propose, /rose, /hug, /kiss, /pat, /bite, /slap, /crush
@Client.on_message(filters.command(["propose", "rose", "hug", "kiss", "pat", "bite", "slap", "crush"], prefixes=["/", "!"]) & filters.group, group=-1)
async def love_actions(client: Client, message: Message):
    cmd = message.command[0].lower()
    if not message.reply_to_message or not message.reply_to_message.from_user:
        await message.reply_text(f"❤️ Kisi dost ko reply karke <code>/{cmd}</code> likhein!")
        message.stop_propagation()

    u1 = message.from_user.mention
    u2 = message.reply_to_message.from_user.mention

    if cmd == "propose":
        txt = f"🌹 <b>ғɪʟᴍʏ ᴘʀᴏᴘᴏsᴀʟ</b> 🌹\n\n{u1} ɴᴇ {u2} ᴋᴏ ʟᴀᴀʟ ɢᴜʟᴀʙ ᴅᴇᴋᴀʀ ᴋᴀʜᴀ:\n<i>\"ɪ ʟᴏᴠᴇ ʏᴏᴜ ᴊᴀᴀɴ! ᴋʏᴀ ᴛᴜᴍ ᴍᴇʀɪ ᴠᴀʟᴇɴᴛɪɴᴇ ʙᴀɴᴏɢɪ?\"</i> 💘✨"
    elif cmd == "rose":
        txt = f"🥀 <b>ᴀ ʀᴇᴅ ʀᴏsᴇ ғᴏʀ ʏᴏᴜ</b> 🥀\n\n{u1} ɴᴇ {u2} ᴋᴏ ᴇᴋ ᴋʜᴜʙsᴜʀᴀᴛ ɢᴜʟᴀʙ ʙʜᴇᴊᴀ ʜᴀɪ! 🌹❤️\n\n<i>{random.choice(SHAYARIS)}</i>"
    elif cmd == "hug":
        txt = f"🤗 <b>ᴡᴀʀᴍ ᴊʜᴀᴘᴘɪ</b> 🤗\n\n{u1} ɴᴇ {u2} ᴋᴏ ᴇᴋ ᴘʏᴀʀɪ sɪ ᴛɪɢʜᴛ ʜᴜɢ ᴅɪ! 💖✨"
    elif cmd == "kiss":
        txt = f"😘 <b>sᴡᴇᴇᴛ ᴋɪss</b> 💋\n\n{u1} ɴᴇ {u2} ᴋᴏ ᴘʏᴀʀᴀ sᴀ ᴋɪss ᴋɪʏᴀ! 🙈❤️"
    elif cmd == "pat":
        txt = f"🥰 <b>ᴄᴜᴛᴇ ᴘᴀᴛ</b> 🥰\n\n{u1} ɴᴇ {u2} ᴋᴇ sᴀʀ ᴘᴀʀ ᴘʏᴀᴀʀ sᴇ ʜᴀᴀᴛʜ ᴘʜᴇʀᴀ! ✨🐾"
    elif cmd == "bite":
        txt = f"🧛 <b>ᴄᴜᴛᴇ ʟᴏᴠᴇ-ʙɪᴛᴇ</b> 😜\n\n{u1} ɴᴇ {u2} ᴋᴏ ᴘʏᴀᴀʀ sᴇ ᴋᴀᴀᴛ ʟɪʏᴀ! 🦷💖"
    elif cmd == "slap":
        txt = f"👋 <b>ᴢᴏʀᴅᴀᴀʀ ᴛʜᴀᴘᴘᴀᴅ</b> 😂\n\n{u1} ɴᴇ {u2} ᴋᴏ ɢʜᴜᴍᴀ ᴋᴀʀ ᴇᴋ ᴛʜᴀᴘᴘᴀᴅ ʟᴀɢᴀʏᴀ! 💥🤣"
    elif cmd == "crush":
        perc = random.randint(40, 100)
        txt = f"💘 <b>sᴇᴄʀᴇᴛ ᴄʀᴜsʜ ᴍᴇᴛᴇʀ</b> 💘\n\n👤 {u1} ➡️ {u2}\n📊 <b>ᴄʀᴜsʜ ʟᴇᴠᴇʟ :</b> <code>{perc}%</code>\n🔥 <i>ʏᴇ ᴘʏᴀᴀʀ ᴊᴀʟᴅ ʜɪ sʜᴀᴀᴅɪ ᴛᴀᴋ ᴊᴀʏᴇɢᴀ!</i>"

    await message.reply_text(txt)
    message.stop_propagation()

# 5. /shayari & /pickup
@Client.on_message(filters.command(["shayari", "pickup"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def shayari_pickup(client: Client, message: Message):
    cmd = message.command[0].lower()
    if cmd == "shayari":
        await message.reply_text(f"🥀 <b>ʀᴏᴍᴀɴᴛɪᴄ sʜᴀʏᴀʀɪ :</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n<i>{random.choice(SHAYARIS)}</i>")
    else:
        await message.reply_text(f"😉 <b>ᴄʟᴀssʏ ᴘɪᴄᴋᴜᴘ ʟɪɴᴇ :</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n<b>{random.choice(PICKUP_LINES)}</b>")
    message.stop_propagation()
