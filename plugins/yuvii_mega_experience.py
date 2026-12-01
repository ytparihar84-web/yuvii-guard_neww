import os
import re
import json
import time
import random
import asyncio
import subprocess
from pyrogram import Client, filters, enums
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

WALLET_FILE = "yuvii_wallets.json"
ACTIVE_WORDLES = {}
ACTIVE_BATTLES = {}
PENDING_DUELS = {}

def load_wallets():
    if os.path.exists(WALLET_FILE):
        try:
            with open(WALLET_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_wallets(data):
    with open(WALLET_FILE, "w") as f:
        json.dump(data, f, indent=2)

def get_bal(uid: int) -> int:
    w = load_wallets()
    return w.get(str(uid), {}).get("coins", 500)

def add_bal(uid: int, name: str, amount: int) -> int:
    w = load_wallets()
    key = str(uid)
    if key not in w:
        w[key] = {"name": name, "coins": 500, "last_daily": 0}
    w[key]["name"] = name
    w[key]["coins"] = max(0, w[key]["coins"] + amount)
    save_wallets(w)
    return w[key]["coins"]

# ==========================================
# 1. ROYAL ECONOMY: /daily, /bal, /rob, /duel, /rich
# ==========================================
@Client.on_message(filters.command(["bal", "balance", "wallet"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def bal_cmd(client: Client, message: Message):
    target = message.reply_to_message.from_user if (message.reply_to_message and message.reply_to_message.from_user) else message.from_user
    coins = get_bal(target.id)
    await message.reply_text(
        f"💰 <b>「 ʏᴜᴠɪɪ ʀᴏʏᴀʟ ᴠᴀᴜʟᴛ 」</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"👤 <b>ᴘʟᴀʏᴇʀ :</b> {target.mention}\n"
        f"🪙 <b>ʙᴀʟᴀɴᴄᴇ :</b> <code>{coins:,} ᴄᴏɪɴs</code>\n\n"
        f"💡 <i>ᴜsᴇ /daily, /rob (ʀᴇᴘʟʏ) & /duel (ʀᴇᴘʟʏ)</i>"
    )
    message.stop_propagation()

@Client.on_message(filters.command("daily", prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def daily_cmd(client: Client, message: Message):
    w = load_wallets()
    key = str(message.from_user.id)
    now = int(time.time())
    user_data = w.get(key, {"name": message.from_user.first_name, "coins": 500, "last_daily": 0})
    if now - user_data.get("last_daily", 0) < 43200:
        rem = 43200 - (now - user_data["last_daily"])
        hrs, mins = divmod(rem // 60, 60)
        await message.reply_text(f"⏳ Aap apna daily reward le chuke hain! Agla reward <b>{hrs}h {mins}m</b> baad milega.")
        message.stop_propagation()
    bonus = random.randint(400, 1000)
    user_data["coins"] = user_data.get("coins", 500) + bonus
    user_data["last_daily"] = now
    user_data["name"] = message.from_user.first_name
    w[key] = user_data
    save_wallets(w)
    await message.reply_text(
        f"🎁 <b>「 ᴅᴀɪʟʏ ʀᴏʏᴀʟ ʀᴇᴡᴀʀᴅ 」</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"🎉 {message.from_user.mention} ᴋᴏ <code>+{bonus} ᴄᴏɪɴs</code> ᴍɪʟᴇ!\n"
        f"💰 <b>ɴᴇᴡ ʙᴀʟᴀɴᴄᴇ :</b> <code>{user_data['coins']:,} ᴄᴏɪɴs</code>"
    )
    message.stop_propagation()

@Client.on_message(filters.command(["rob", "steal"], prefixes=["/", "!"]) & filters.group, group=-4)
async def rob_cmd(client: Client, message: Message):
    if not message.reply_to_message or not message.reply_to_message.from_user:
        await message.reply_text("🥷 Kisi member ke message par reply karke <code>/rob</code> likhein!")
        message.stop_propagation()
    thief = message.from_user
    victim = message.reply_to_message.from_user
    if victim.id == thief.id or victim.is_bot:
        await message.reply_text("❌ Apne aap ko ya bot ko rob nahi kar sakte!")
        message.stop_propagation()

    v_bal = get_bal(victim.id)
    if v_bal < 150:
        await message.reply_text(f"🥺 {victim.mention} pehle se hi gareeb hai (<code>{v_bal} coins</code>)!")
        message.stop_propagation()

    if random.random() < 0.52:
        loot = random.randint(80, min(400, v_bal // 2))
        add_bal(victim.id, victim.first_name, -loot)
        new_t = add_bal(thief.id, thief.first_name, loot)
        await message.reply_text(
            f"🥷 <b>「 ʜᴇɪsᴛ sᴜᴄᴄᴇssғᴜʟ 」</b> 💰\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🔥 {thief.mention} ɴᴇ {victim.mention} ᴋᴇ ᴠᴀᴜʟᴛ sᴇ <code>{loot} ᴄᴏɪɴs</code> ᴄʜᴜʀᴀ ʟɪʏᴇ!\n"
            f"💳 <b>ʏᴏᴜʀ ʙᴀʟᴀɴᴄᴇ :</b> <code>{new_t:,} ᴄᴏɪɴs</code>"
        )
    else:
        fine = random.randint(100, 250)
        new_t = add_bal(thief.id, thief.first_name, -fine)
        await message.reply_text(
            f"🚨 <b>「 ʙᴜsᴛᴇᴅ ʙʏ ʏᴜᴠɪɪ ᴘᴏʟɪᴄᴇ 」</b> 🚔\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"😂 {thief.mention} ᴄʜᴏʀɪ ᴋᴀʀᴛᴇ ʜᴜᴇ ᴘᴀᴋᴅᴇ ɢᴀʏᴇ ᴀᴜʀ <code>{fine} ᴄᴏɪɴs</code> ғɪɴᴇ ʙʜᴀʀᴀ!"
        )
    message.stop_propagation()

@Client.on_message(filters.command(["duel", "fight"], prefixes=["/", "!"]) & filters.group, group=-4)
async def duel_cmd(client: Client, message: Message):
    if not message.reply_to_message or not message.reply_to_message.from_user:
        await message.reply_text("⚔️ Kisi dost par reply karke likhein: <code>/duel 200</code>")
        message.stop_propagation()
    p1 = message.from_user
    p2 = message.reply_to_message.from_user
    if p1.id == p2.id or p2.is_bot:
        await message.reply_text("❌ Kisi real player ko challenge karein!")
        message.stop_propagation()
    bet = int(message.command[1]) if (len(message.command) > 1 and message.command[1].isdigit()) else 200
    bet = max(50, min(5000, bet))

    if get_bal(p1.id) < bet or get_bal(p2.id) < bet:
        await message.reply_text(f"❌ Dono players ke paas kam se kam <code>{bet} coins</code> hone chahiye!")
        message.stop_propagation()

    did = f"{p1.id}_{p2.id}_{int(time.time())}"
    PENDING_DUELS[did] = {"p1": p1, "p2": p2, "bet": bet}
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("⚔️ ᴀᴄᴄᴇᴘᴛ ᴅᴜᴇʟ", callback_data=f"duel_yes:{did}"),
        InlineKeyboardButton("🏳️ ᴅᴇᴄʟɪɴᴇ", callback_data=f"duel_no:{did}")
    ]])
    await message.reply_text(
        f"⚔️ <b>「 ʀᴏʏᴀʟ ᴀʀᴇɴᴀ ᴄʜᴀʟʟᴇɴɢᴇ 」</b> 🔥\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"🥊 {p1.mention} <b>ᴠs</b> {p2.mention}\n"
        f"🪙 <b>ʙᴇᴛ ᴀᴍᴏᴜɴᴛ :</b> <code>{bet} ᴄᴏɪɴs</code>\n\n"
        f"<i>{p2.first_name}, niche button dabakar fight accept karein!</i>",
        reply_markup=kb
    )
    message.stop_propagation()

@Client.on_callback_query(filters.regex(r"^duel_(yes|no):"), group=-10)
async def duel_cb(client: Client, cq: CallbackQuery):
    action, did = cq.data.split(":", 1)
    d = PENDING_DUELS.get(did)
    if not d:
        await cq.answer("❌ Challenge expire ho gaya!", show_alert=True)
        return
    if cq.from_user.id != d["p2"].id:
        await cq.answer("🚫 Sirf challenged player hi accept/decline kar sakta hai!", show_alert=True)
        return
    del PENDING_DUELS[did]
    if action == "duel_no":
        await cq.message.edit_text(f"🏳️ {d['p2'].mention} ne duel se peeche hatne ka faisla kiya!")
        return

    p1, p2, bet = d["p1"], d["p2"], d["bet"]
    winner, loser = (p1, p2) if random.random() < 0.5 else (p2, p1)
    add_bal(winner.id, winner.first_name, bet)
    add_bal(loser.id, loser.first_name, -bet)
    moves = ["Dragon Uppercut", "Neon Shadow Strike", "Royal Thunder Kick", "Final Finisher"]
    await cq.message.edit_text(
        f"🏆 <b>「 ᴅᴜᴇʟ ᴡɪɴɴᴇʀ : {winner.first_name.upper()} 」</b> 👑\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"⚡ <b>ғɪɴɪsʜɪɴɢ ᴍᴏᴠᴇ :</b> <i>{random.choice(moves)}</i>\n"
        f"🥇 <b>ᴡɪɴɴᴇʀ :</b> {winner.mention} (<code>+{bet} ᴄᴏɪɴs</code>)\n"
        f"💀 <b>ʟᴏsᴇʀ :</b> {loser.mention} (<code>-{bet} ᴄᴏɪɴs</code>)"
    )

@Client.on_message(filters.command(["rich", "leaderboard", "lb"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def rich_lb_cmd(client: Client, message: Message):
    w = load_wallets()
    if not w:
        await message.reply_text("📊 Abhi leaderboard khaali hai—<code>/daily</code> se shuru karein!")
        message.stop_propagation()
    top = sorted(w.items(), key=lambda x: x[1].get("coins", 0), reverse=True)[:10]
    medals = ["🥇", "🥈", "🥉"] + ["🏅"] * 7
    lines = [f"{medals[i]} <b>{v.get('name', 'Player')}</b> — <code>{v.get('coins', 0):,} ᴄᴏɪɴs</code>" for i, (_, v) in enumerate(top)]
    await message.reply_text(
        f"👑 <b>「 ʏᴜᴠɪɪ ʀɪᴄʜᴇsᴛ ᴘʟᴀʏᴇʀs ᴛᴏᴘ 10 」</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n" + "\n".join(lines)
    )
    message.stop_propagation()

# ==========================================
# 2. LIVE WORDLE GAME: /wordle
# ==========================================
WORDLE_WORDS = [
    "TIGER", "CROWN", "FLAME", "STORM", "GHOST", "POWER", "LIGHT", "SWORD",
    "EAGLE", "ROYAL", "CYBER", "MAGIC", "BRAIN", "SMART", "DREAM", "WORLD"
]

@Client.on_message(filters.command("wordle", prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def start_wordle_cmd(client: Client, message: Message):
    secret = random.choice(WORDLE_WORDS)
    ACTIVE_WORDLES[message.chat.id] = {"word": secret, "tries": []}
    await message.reply_text(
        "🟩🟨⬛ <b>「 ʏᴜᴠɪɪ ʟɪᴠᴇ ᴡᴏʀᴅʟᴇ 」</b>\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        "🎯 Maine ek <b>5-letter English word</b> socha hai!\n"
        "💬 Group me koi bhi <b>5-letter word</b> likhein (jaise <code>SMART</code> ya <code>CROWN</code>)—main live hint dunga!\n"
        "🏆 Jeetne wale ko <code>+300 ᴄᴏɪɴs</code> milenge!"
    )
    message.stop_propagation()

@Client.on_message(filters.text & ~filters.forwarded, group=2)
async def wordle_guess_listener(client: Client, message: Message):
    cid = message.chat.id
    if cid not in ACTIVE_WORDLES or not message.text:
        return
    guess = message.text.strip().upper()
    if not re.match(r"^[A-Z]{5}$", guess):
        return
    game = ACTIVE_WORDLES[cid]
    secret = game["word"]
    boxes = []
    for i, ch in enumerate(guess):
        if ch == secret[i]:
            boxes.append("🟩")
        elif ch in secret:
            boxes.append("🟨")
        else:
            boxes.append("⬛")
    row_str = f"{''.join(boxes)}  <code>{guess}</code>"
    game["tries"].append(row_str)

    if guess == secret:
        del ACTIVE_WORDLES[cid]
        new_b = add_bal(message.from_user.id, message.from_user.first_name, 300)
        await message.reply_text(
            f"🎉 <b>「 ᴡᴏʀᴅʟᴇ ᴡɪɴɴᴇʀ : {message.from_user.first_name.upper()} 」</b> 🏆\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n" +
            "\n".join(game["tries"]) +
            f"\n\n✅ <b>sᴇᴄʀᴇᴛ ᴡᴏʀᴅ :</b> <code>{secret}</code>\n"
            f"🪙 <b>ʀᴇᴡᴀʀᴅ :</b> <code>+300 ᴄᴏɪɴs</code> (Total: <code>{new_b:,}</code>)"
        )
    elif len(game["tries"]) >= 6:
        del ACTIVE_WORDLES[cid]
        await message.reply_text(
            f"💀 <b>「 ɢᴀᴍᴇ ᴏᴠᴇʀ • 6 ᴛʀɪᴇs ᴜsᴇᴅ 」</b>\n\n" +
            "\n".join(game["tries"]) +
            f"\n\n🔑 <b>sᴇᴄʀᴇᴛ ᴡᴏʀᴅ ᴡᴀs :</b> <code>{secret}</code>"
        )
    else:
        await message.reply_text(
            f"🟩🟨⬛ <b>ᴡᴏʀᴅʟᴇ ({len(game['tries'])}/6) :</b>\n\n" + "\n".join(game["tries"])
        )

# ==========================================
# 3. AI MEME GENERATOR: /meme Top Text | Bottom Text (Reply to photo)
# ==========================================
@Client.on_message(filters.command(["meme", "makememe"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def meme_maker_cmd(client: Client, message: Message):
    rep = message.reply_to_message
    if not rep or not rep.photo or len(message.command) < 2:
        await message.reply_text("😂 Kisi photo par reply karke likhein:\n<code>/meme Padhai Karle Bhai | Kal Exam Hai</code>")
        message.stop_propagation()
    raw = message.text.split(None, 1)[1]
    parts = [p.strip().replace("'", "").replace(":", "") for p in raw.split("|")]
    top_t = parts[0][:35].upper()
    bot_t = parts[1][:35].upper() if len(parts) > 1 else ""

    os.makedirs("downloads", exist_ok=True)
    src = await rep.download(file_name=f"downloads/m_in_{message.from_user.id}.jpg")
    out = f"downloads/m_out_{message.from_user.id}.jpg"
    vf = (
        f"scale=720:-2,"
        f"drawtext=text='{top_t}':fontcolor=white:fontsize=42:borderw=3:bordercolor=black:x=(w-text_w)/2:y=25,"
        f"drawtext=text='{bot_t}':fontcolor=white:fontsize=42:borderw=3:bordercolor=black:x=(w-text_w)/2:y=h-text_h-25"
    )
    try:
        subprocess.run(["ffmpeg", "-y", "-i", src, "-vf", vf, out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(out):
            await message.reply_photo(out, caption=f"😂 <b>ᴍᴇᴍᴇ ʙʏ {message.from_user.mention}</b>")
        else:
            await message.reply_text("❌ Meme render nahi ho paya.")
    finally:
        for p in (src, out):
            if os.path.exists(p):
                os.remove(p)
    message.stop_propagation()
