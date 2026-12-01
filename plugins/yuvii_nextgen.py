import os
import re
import ssl
import time
import random
import asyncio
import urllib.request
import urllib.parse
from pyrogram import Client, filters, enums
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

OWNER_ID = 8790453568
WHISPERS = {}

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

# 1. /imagine [prompt] — Real HD AI Art & Image Generator
@Client.on_message(filters.command(["imagine", "draw", "genimg", "art"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def imagine_ai_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🎨 <b>ᴜsᴀɢᴇ :</b> <code>/imagine royal lion with blue neon crown</code>")
        message.stop_propagation()
    prompt = message.text.split(None, 1)[1].strip()
    st = await message.reply_text(f"🎨 <b>ᴀɪ ᴀʀᴛ ɢᴇɴᴇʀᴀᴛᴇ ʜᴏ ʀᴀʜɪ ʜᴀɪ...</b>\n<i>Prompt: {prompt[:60]}</i>")
    os.makedirs("downloads", exist_ok=True)
    img_path = f"downloads/ai_{message.from_user.id}_{int(time.time())}.jpg"
    seed = random.randint(1000, 999999)
    url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?width=1024&height=1024&seed={seed}&nologo=true"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    loop = asyncio.get_event_loop()
    try:
        def download_img():
            with urllib.request.urlopen(req, timeout=25, context=CTX) as r, open(img_path, "wb") as f:
                f.write(r.read())
        await loop.run_in_executor(None, download_img)
        await st.delete()
        await message.reply_photo(
            img_path,
            caption=(
                f"🎨 <b>「 ʏᴜᴠɪɪ ᴀɪ ɪᴍᴀɢᴇ sᴛᴜᴅɪᴏ 」</b>\n"
                f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
                f"✨ <b>ᴘʀᴏᴍᴘᴛ :</b> <i>{prompt[:150]}</i>\n"
                f"👑 <b>ʙʏ :</b> {message.from_user.mention}"
            )
        )
    except Exception as e:
        await st.edit_text(f"❌ Image generate karne me server busy hai, dobara try karein: <code>{e}</code>")
    finally:
        if os.path.exists(img_path):
            os.remove(img_path)
    message.stop_propagation()

# 2. /whisper @user [secret message] (Or reply to a user: /whisper secret message)
@Client.on_message(filters.command(["whisper", "secret", "w"], prefixes=["/", "!"]) & filters.group, group=-4)
async def whisper_cmd(client: Client, message: Message):
    sender = message.from_user
    target_user = None
    secret_text = ""

    if message.reply_to_message and message.reply_to_message.from_user and len(message.command) > 1:
        target_user = message.reply_to_message.from_user
        secret_text = message.text.split(None, 1)[1].strip()
    elif len(message.command) > 2:
        try:
            target_user = await client.get_users(message.command[1])
            secret_text = message.text.split(None, 2)[2].strip()
        except Exception:
            pass

    if not target_user or not secret_text:
        await message.reply_text(
            "🤫 <b>sᴇᴄʀᴇᴛ ᴡʜɪsᴘᴇʀ ᴜsᴀɢᴇ :</b>\n"
            "• <code>/whisper @username Tumhara secret message</code>\n"
            "• Ya kisi ke message par reply karke: <code>/whisper Secret baat</code>"
        )
        message.stop_propagation()

    try:
        await message.delete()
    except Exception:
        pass

    wid = f"{sender.id}_{target_user.id}_{int(time.time())}"
    WHISPERS[wid] = {"sender": sender.id, "target": target_user.id, "msg": secret_text[:190]}

    kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔐 ʀᴇᴀᴅ sᴇᴄʀᴇᴛ ᴍᴇssᴀɢᴇ", callback_data=f"wsp:{wid}")]])
    await client.send_message(
        message.chat.id,
        f"🤫 <b>sᴇᴄʀᴇᴛ ᴡʜɪsᴘᴇʀ ғᴏʀ {target_user.mention}</b>\n"
        f"<i>Only {target_user.first_name} can open this message!</i>",
        reply_markup=kb
    )
    message.stop_propagation()

@Client.on_callback_query(filters.regex(r"^wsp:"), group=-10)
async def whisper_read_cb(client: Client, cq: CallbackQuery):
    wid = cq.data.split(":", 1)[1]
    data = WHISPERS.get(wid)
    if not data:
        await cq.answer("❌ Ye secret message expire ho chuka hai!", show_alert=True)
        return
    uid = cq.from_user.id
    if uid not in (data["target"], data["sender"], OWNER_ID):
        await cq.answer("🚫 Ye secret message tumhare liye nahi hai! Apne kaam se kaam rakho 😎", show_alert=True)
        return
    await cq.answer(f"🔐 Secret: {data['msg']}", show_alert=True)

# 3. /hack (Reply to a friend — Live Animated Hacker Terminal Prank)
@Client.on_message(filters.command(["hack", "prankhack"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def live_hack_prank(client: Client, message: Message):
    target = message.reply_to_message.from_user if (message.reply_to_message and message.reply_to_message.from_user) else message.from_user
    if target.id == OWNER_ID:
        await message.reply_text("🛡️ <b>ᴀᴄᴄᴇss ᴅᴇɴɪᴇᴅ!</b> Yuvii Thakur ka firewall hack karna namumkin hai! 👑🔥")
        message.stop_propagation()

    st = await message.reply_text(f"💻 <code>[10%] Initializing Yuvii Exploit Framework on {target.first_name}...</code>")
    steps = [
        f"📡 <code>[35%] Bypassing firewall & locating device IP...</code>",
        f"🔓 <code>[65%] Extracting WhatsApp chats & secret gallery...</code>",
        f"📂 <code>[90%] Uploading data to Yuvii Cloud Server...</code>",
        (
            f"💀 <b>「 ʜᴀᴄᴋ ᴄᴏᴍᴘʟᴇᴛᴇ • 100% ᴘᴡɴᴇᴅ 」</b>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
            f"🎯 <b>ᴛᴀʀɢᴇᴛ :</b> {target.mention}\n"
            f"📱 <b>ᴅᴇᴠɪᴄᴇ :</b> <code>Android 15 (Rooted)</code>\n"
            f"🔐 <b>ᴘᴀssᴡᴏʀᴅ :</b> <code>ilove_samosa_123</code>\n"
            f"📂 <b>sᴇᴄʀᴇᴛ ғɪʟᴇ :</b> <code>crush_photos_hidden.zip</code>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
            f"😂 <i>Just a prank by Yuvii Thakur VIP Suite!</i>"
        )
    ]
    for s in steps:
        await asyncio.sleep(1.3)
        try:
            await st.edit_text(s)
        except Exception:
            break
    message.stop_propagation()

# 4. /avatar or /dp (Reply or @user — Download Full HD Profile Photo)
@Client.on_message(filters.command(["avatar", "dp", "pfp"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def avatar_cmd(client: Client, message: Message):
    target = message.reply_to_message.from_user if (message.reply_to_message and message.reply_to_message.from_user) else message.from_user
    if len(message.command) > 1 and not message.reply_to_message:
        try:
            target = await client.get_users(message.command[1])
        except Exception:
            pass
    photos = [p async for p in client.get_chat_photos(target.id, limit=1)]
    if not photos:
        await message.reply_text("❌ Is user ki profile photo hidden hai ya lagi nahi hai!")
        message.stop_propagation()
    await message.reply_photo(photos[0].file_id, caption=f"🖼️ <b>ʜᴅ ᴘʀᴏғɪʟᴇ ᴅᴘ :</b> {target.mention}\n🆔 <code>{target.id}</code>")
    message.stop_propagation()

# 5. /font [text] — Royal Unicode Stylish Name Studio
@Client.on_message(filters.command(["font", "style", "fancy"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def font_studio_cmd(client: Client, message: Message):
    txt = message.text.split(None, 1)[1] if len(message.command) > 1 else (message.from_user.first_name or "Yuvii")
    base = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    styles = [
        ("sᴍᴀʟʟ ᴄᴀᴘs", "ᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢ"),
        ("ʀᴏʏᴀʟ ʙᴏʟᴅ", "𝐚𝐛𝐜𝐝𝐞𝐟𝐠𝐡𝐢𝐣𝐤𝐥𝐦𝐧𝐨𝐩𝐪𝐫𝐬𝐭𝐮𝐯𝐰𝐱𝐲𝐳𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙"),
        ("ɢᴏᴛʜɪᴄ ᴅᴀʀᴋ", "𝔞𝔟𝔠𝔡𝔢𝔣𝔤𝔥𝔦𝔧𝔨𝔩𝔪𝔫𝔬𝔭𝔮𝔯𝔰𝔱𝔲𝔳𝔴𝔵𝔶𝔷𝔄𝔅ℭ𝔇𝔈𝔉𝔊ℌℑ𝔍𝔎𝔏𝔐𝔑𝔒𝔓𝔔ℜ𝔖𝔗𝔘𝔙𝔚𝔛𝔜ℨ"),
        ("sᴄʀɪᴘᴛ ᴠɪᴘ", "𝓪𝓫𝓬𝓭𝓮𝓯𝓰𝓱𝓲𝓳𝓴𝓵𝓶𝓷𝓸𝓹𝓺𝓻𝓼𝓽𝓾𝓿𝔀𝔁𝔂𝔃𝓐𝓑𝓒𝓓𝓔𝓕𝓖𝓗𝓘𝓙𝓚𝓛𝓜𝓝𝓞𝓟𝓠𝓡𝓢𝓣𝓤𝓥𝓦𝓧𝓨𝓩"),
        ("ᴍᴏɴᴏsᴘᴀᴄᴇ", "𝚊𝚋𝚌𝚍𝚎𝚏𝚐𝚑𝚒𝚓𝚔𝚕𝚖𝚗𝚘𝚙𝚚𝚛𝚜𝚝𝚞𝚟𝚠𝚡𝚢𝚣𝙰𝙱𝙲𝙳𝙴𝙵𝙶𝙷𝙸𝙹𝙺𝙻𝙼𝙽𝙾𝙿𝚀𝚁𝚂𝚃𝚄𝚅𝚆𝚇𝚈𝚉")
    ]
    out = [f"✨ <b>「 ʏᴜᴠɪɪ ʀᴏʏᴀʟ ғᴏɴᴛ sᴛᴜᴅɪᴏ 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"]
    for label, mapping in styles:
        styled = txt.translate(str.maketrans(base, mapping))
        out.append(f"• <b>{label} :</b>\n  <code>ᥫ᭡ {styled} ❄️</code>\n")
    await message.reply_text("\n".join(out))
    message.stop_propagation()

# 6. /truth & /dare — Group Masti Game
@Client.on_message(filters.command(["truth", "dare"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def truth_dare_cmd(client: Client, message: Message):
    cmd = message.command[0].lower()
    truths = [
        "Is group me sabse zyada pasand kaun aata hai? Sach-sach naam batao!",
        "Aaj tak ka sabse bada jhooth jo tumne apne best friend se bola ho?",
        "Apne phone ki last search history kya thi? Bina sharmaaye batao!",
        "Kya kabhi kisi ko stalk karte hue galti se like/message bhej diya hai?"
    ]
    dares = [
        "Agle 5 minute tak group me sirf shayari me baat karo!",
        "Group me kisi ek member ki tareef me 3 lines likho!",
        "Apna sabse funny selfie ya voice note group me bhejo!",
        "Apne status/bio me 10 minute ke liye 'Yuvii Thakur Fan 👑' likho!"
    ]
    pick = random.choice(truths if cmd == "truth" else dares)
    icon = "🤔 <b>ᴛʀᴜᴛʜ</b>" if cmd == "truth" else "🔥 <b>ᴅᴀʀᴇ</b>"
    await message.reply_text(f"{icon} <b>ғᴏʀ {message.from_user.mention} :</b>\n\n<blockquote>{pick}</blockquote>")
    message.stop_propagation()
