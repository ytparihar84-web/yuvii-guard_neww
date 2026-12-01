import time
import json
import random
import asyncio
from pyrogram import Client, filters
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

MINES_GAMES = {}
TTT_GAMES = {}
TRIVIA_GAMES = {}

# ==========================================
# 1. /mines [bet] — Live 5x5 Stake-Style Diamond Mines Game
# ==========================================
def build_mines_kb(gid: str, game: dict, reveal_all: bool = False):
    rows = []
    for r in range(5):
        row_btns = []
        for c in range(5):
            idx = r * 5 + c
            if idx in game["opened"] or reveal_all:
                lbl = "💣" if idx in game["bombs"] else "💎"
                row_btns.append(InlineKeyboardButton(lbl, callback_data=f"m_noop:{gid}"))
            else:
                row_btns.append(InlineKeyboardButton("⬛", callback_data=f"m_tap:{gid}:{idx}"))
        rows.append(row_btns)
    if not reveal_all and game["safe_hits"] > 0:
        win_amt = int(game["bet"] * (1 + game["safe_hits"] * 0.35))
        rows.append([InlineKeyboardButton(f"💰 ᴄᴀsʜᴏᴜᴛ ({win_amt} ᴄᴏɪɴs)", callback_data=f"m_cash:{gid}")])
    return InlineKeyboardMarkup(rows)

@Client.on_message(filters.command(["mines", "mine", "bomb"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def start_mines_cmd(client: Client, message: Message):
    from plugins.yuvii_mega_experience import get_bal, add_bal
    uid = message.from_user.id
    bet = int(message.command[1]) if (len(message.command) > 1 and message.command[1].isdigit()) else 100
    bet = max(50, min(2000, bet))
    if get_bal(uid) < bet:
        await message.reply_text(f"❌ Aapke paas <code>{bet} coins</code> nahi hain! Pehle <code>/daily</code> claim karein.")
        message.stop_propagation()

    add_bal(uid, message.from_user.first_name, -bet)
    gid = f"{uid}_{int(time.time())}"
    bombs = set(random.sample(range(25), 5))
    game = {"uid": uid, "name": message.from_user.first_name, "bet": bet, "bombs": bombs, "opened": set(), "safe_hits": 0, "active": True}
    MINES_GAMES[gid] = game

    await message.reply_text(
        f"💎💣 <b>「 ʏᴜᴠɪɪ ᴅɪᴀᴍᴏɴᴅ ᴍɪɴᴇs 」</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
        f"👤 <b>ᴘʟᴀʏᴇʀ :</b> {message.from_user.mention} | 🪙 <b>ʙᴇᴛ :</b> <code>{bet}</code>\n"
        f"<i>20 Diamonds & 5 Bombs chhupe hain! Tiles kholein ya Cashout karein:</i>",
        reply_markup=build_mines_kb(gid, game)
    )
    message.stop_propagation()

@Client.on_callback_query(filters.regex(r"^m_(tap|cash|noop):"), group=-10)
async def mines_cb(client: Client, cq: CallbackQuery):
    parts = cq.data.split(":")
    action, gid = parts[0], parts[1]
    game = MINES_GAMES.get(gid)
    if not game or not game["active"]:
        await cq.answer("❌ Ye game khatam ho chuka hai!", show_alert=True)
        return
    if cq.from_user.id != game["uid"]:
        await cq.answer("🚫 Ye kisi aur player ka game hai! Apna /mines start karein.", show_alert=True)
        return
    if action == "m_noop":
        await cq.answer()
        return

    from plugins.yuvii_mega_experience import add_bal
    if action == "m_cash":
        game["active"] = False
        win_amt = int(game["bet"] * (1 + game["safe_hits"] * 0.35))
        new_b = add_bal(game["uid"], game["name"], win_amt)
        await cq.message.edit_text(
            f"🏆 <b>「 ᴍɪɴᴇs ᴄᴀsʜᴏᴜᴛ ᴡɪɴɴᴇʀ 」</b> 💰\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
            f"👤 <b>ᴘʟᴀʏᴇʀ :</b> {cq.from_user.mention}\n"
            f"💎 <b>ᴅɪᴀᴍᴏɴᴅs :</b> <code>{game['safe_hits']}</code> | 🎉 <b>ᴡᴏɴ :</b> <code>+{win_amt} ᴄᴏɪɴs</code>\n"
            f"💳 <b>ɴᴇᴡ ʙᴀʟᴀɴᴄᴇ :</b> <code>{new_b:,} ᴄᴏɪɴs</code>",
            reply_markup=build_mines_kb(gid, game, reveal_all=True)
        )
        return

    idx = int(parts[2])
    game["opened"].add(idx)
    if idx in game["bombs"]:
        game["active"] = False
        await cq.message.edit_text(
            f"💥 <b>「 ʙᴏᴏᴍ! ʏᴏᴜ ʜɪᴛ ᴀ ʙᴏᴍʙ 」</b> 💀\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
            f"👤 <b>ᴘʟᴀʏᴇʀ :</b> {cq.from_user.mention}\n"
            f"💸 <b>ʟᴏsᴛ ʙᴇᴛ :</b> <code>-{game['bet']} ᴄᴏɪɴs</code>",
            reply_markup=build_mines_kb(gid, game, reveal_all=True)
        )
    else:
        game["safe_hits"] += 1
        win_amt = int(game["bet"] * (1 + game["safe_hits"] * 0.35))
        await cq.message.edit_text(
            f"💎 <b>「 ᴅɪᴀᴍᴏɴᴅ ғᴏᴜɴᴅ! ({game['safe_hits']}/20) 」</b>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
            f"👤 <b>ᴘʟᴀʏᴇʀ :</b> {cq.from_user.mention}\n"
            f"💰 <b>ᴄᴜʀʀᴇɴᴛ ᴘᴀʏᴏᴜᴛ :</b> <code>{win_amt} ᴄᴏɪɴs</code>",
            reply_markup=build_mines_kb(gid, game)
        )
    await cq.answer()

# ==========================================
# 2. /ttt (Reply to Friend) — Live 2-Player Interactive Tic-Tac-Toe
# ==========================================
def build_ttt_kb(tid: str, board: list):
    rows = []
    for r in range(3):
        row = []
        for c in range(3):
            idx = r * 3 + c
            cell = board[idx]
            lbl = "❌" if cell == "X" else ("⭕" if cell == "O" else "⬜")
            row.append(InlineKeyboardButton(lbl, callback_data=f"ttt:{tid}:{idx}"))
        rows.append(row)
    return InlineKeyboardMarkup(rows)

def check_ttt_winner(b):
    wins = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
    for x, y, z in wins:
        if b[x] and b[x] == b[y] == b[z]:
            return b[x]
    if all(b):
        return "DRAW"
    return None

@Client.on_message(filters.command(["ttt", "tictactoe"], prefixes=["/", "!"]) & filters.group, group=-4)
async def start_ttt_cmd(client: Client, message: Message):
    if not message.reply_to_message or not message.reply_to_message.from_user:
        await message.reply_text("❌⭕ Kisi dost ke message par reply karke <code>/ttt</code> likhein!")
        message.stop_propagation()
    p1 = message.from_user
    p2 = message.reply_to_message.from_user
    if p1.id == p2.id or p2.is_bot:
        await message.reply_text("❌ Kisi real dost ko challenge karein!")
        message.stop_propagation()

    tid = f"{p1.id}_{p2.id}_{int(time.time())}"
    TTT_GAMES[tid] = {"p1": p1, "p2": p2, "turn": p1.id, "board": [""] * 9, "active": True}
    await message.reply_text(
        f"❌⭕ <b>「 ʏᴜᴠɪɪ ᴛɪᴄ-ᴛᴀᴄ-ᴛᴏᴇ ᴀʀᴇɴᴀ 」</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"❌ <b>ᴘʟᴀʏᴇʀ 1 :</b> {p1.mention}\n"
        f"⭕ <b>ᴘʟᴀʏᴇʀ 2 :</b> {p2.mention}\n\n"
        f"👉 <b>ᴛᴜʀɴ :</b> {p1.mention} (❌)",
        reply_markup=build_ttt_kb(tid, [""] * 9)
    )
    message.stop_propagation()

@Client.on_callback_query(filters.regex(r"^ttt:"), group=-10)
async def ttt_cb(client: Client, cq: CallbackQuery):
    _, tid, idx_str = cq.data.split(":")
    idx = int(idx_str)
    g = TTT_GAMES.get(tid)
    if not g or not g["active"]:
        await cq.answer("❌ Game khatam ho chuka hai!", show_alert=True)
        return
    uid = cq.from_user.id
    if uid not in (g["p1"].id, g["p2"].id):
        await cq.answer("🚫 Aap is match me nahi hain!", show_alert=True)
        return
    if uid != g["turn"]:
        await cq.answer("⏳ Abhi saamne wale ki turn hai!", show_alert=True)
        return
    if g["board"][idx] != "":
        await cq.answer("⚠️ Ye box pehle se bhara hai!")
        return

    mark = "X" if uid == g["p1"].id else "O"
    g["board"][idx] = mark
    res = check_ttt_winner(g["board"])
    from plugins.yuvii_mega_experience import add_bal

    if res in ("X", "O"):
        g["active"] = False
        winner = g["p1"] if res == "X" else g["p2"]
        add_bal(winner.id, winner.first_name, 500)
        await cq.message.edit_text(
            f"🏆 <b>「 ᴛɪᴄ-ᴛᴀᴄ-ᴛᴏᴇ ᴡɪɴɴᴇʀ : {winner.first_name.upper()} 」</b>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🥇 {winner.mention} ɴᴇ ᴍᴀᴛᴄʜ ᴊᴇᴇᴛ ʟɪʏᴀ (<code>+500 ᴄᴏɪɴs</code>)!",
            reply_markup=build_ttt_kb(tid, g["board"])
        )
    elif res == "DRAW":
        g["active"] = False
        await cq.message.edit_text(
            f"🤝 <b>「 ᴍᴀᴛᴄʜ ᴅʀᴀᴡ! 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>",
            reply_markup=build_ttt_kb(tid, g["board"])
        )
    else:
        next_p = g["p2"] if uid == g["p1"].id else g["p1"]
        g["turn"] = next_p.id
        next_sym = "⭕" if next_p.id == g["p2"].id else "❌"
        await cq.message.edit_text(
            f"❌⭕ <b>「 ʏᴜᴠɪɪ ᴛɪᴄ-ᴛᴀᴄ-ᴛᴏᴇ ᴀʀᴇɴᴀ 」</b>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"❌ {g['p1'].mention}  <b>ᴠs</b>  ⭕ {g['p2'].mention}\n"
            f"👉 <b>ᴛᴜʀɴ :</b> {next_p.mention} ({next_sym})",
            reply_markup=build_ttt_kb(tid, g["board"])
        )
    await cq.answer()

# ==========================================
# 3. /trivia — Fastest-Finger-First KBC Button Battle
# ==========================================
TRIVIA_BANK = [
    ("Bharat ke Samvidhan ka Janak (Father of Indian Constitution) kise kaha jata hai?", ["Mahatma Gandhi", "Dr. B.R. Ambedkar", "Jawaharlal Nehru", "Sardar Patel"], 1),
    ("Saurmandal (Solar System) ka sabse bada grah kaunsa hai?", ["Prithvi (Earth)", "Mangal (Mars)", "Brihaspati (Jupiter)", "Shani (Saturn)"], 2),
    ("Computer ka dimaag (Brain of Computer) kise kehte hain?", ["RAM", "Hard Disk", "CPU", "Monitor"], 2),
    ("ISRO ka mukhyalaya (Headquarters) kahan sthit hai?", ["New Delhi", "Mumbai", "Bengaluru", "Hyderabad"], 2),
    ("Paani ka rasayanik sutra (Chemical Formula) kya hai?", ["CO2", "H2O", "NaCl", "O2"], 1),
    ("Bharat ki sabse lambi nadi kaunsi hai?", ["Yamuna", "Godavari", "Ganga", "Brahmaputra"], 2),
    ("World Wide Web (WWW) ka avishkar kisne kiya tha?", ["Bill Gates", "Tim Berners-Lee", "Elon Musk", "Mark Zuckerberg"], 1),
]

@Client.on_message(filters.command(["trivia", "kbc", "fastquiz"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def trivia_cmd(client: Client, message: Message):
    q, opts, ans_idx = random.choice(TRIVIA_BANK)
    qid = f"{message.chat.id}_{int(time.time())}"
    TRIVIA_GAMES[qid] = {"ans": ans_idx, "solved": False, "correct_text": opts[ans_idx]}

    rows = []
    labels = ["🇦", "🇧", "🇨", "🇩"]
    for i, opt in enumerate(opts):
        rows.append([InlineKeyboardButton(f"{labels[i]} {opt}", callback_data=f"triv:{qid}:{i}")])

    await message.reply_text(
        f"⚡ <b>「 ғᴀsᴛᴇsᴛ ғɪɴɢᴇʀ ᴋʙᴄ ᴛʀɪᴠɪᴀ 」</b> 🏆\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"❓ <b>{q}</b>\n\n"
        f"<i>Sabse pehle sahi button dabane wale ko +250 Coins milenge!</i>",
        reply_markup=InlineKeyboardMarkup(rows)
    )
    message.stop_propagation()

@Client.on_callback_query(filters.regex(r"^triv:"), group=-10)
async def trivia_cb(client: Client, cq: CallbackQuery):
    _, qid, pick_str = cq.data.split(":")
    pick = int(pick_str)
    g = TRIVIA_GAMES.get(qid)
    if not g or g["solved"]:
        await cq.answer("⏳ Kisi ne pehle hi jawab de diya hai!", show_alert=True)
        return
    if pick != g["ans"]:
        await cq.answer("❌ Galat jawab! Dusra try mat karna 😎", show_alert=True)
        return

    g["solved"] = True
    from plugins.yuvii_mega_experience import add_bal
    new_b = add_bal(cq.from_user.id, cq.from_user.first_name, 250)
    await cq.message.edit_text(
        f"🏆 <b>「 ғᴀsᴛᴇsᴛ ᴡɪɴɴᴇʀ : {cq.from_user.first_name.upper()} 」</b> ⚡\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"✅ <b>sᴀʜɪ ᴊᴀᴡᴀʙ :</b> <code>{g['correct_text']}</code>\n"
        f"🥇 <b>ᴡɪɴɴᴇʀ :</b> {cq.from_user.mention} (<code>+250 ᴄᴏɪɴs</code>)\n"
        f"💰 <b>ʙᴀʟᴀɴᴄᴇ :</b> <code>{new_b:,} ᴄᴏɪɴs</code>"
    )
    await cq.answer("🎉 Sahi Jawab! +250 Coins!")
