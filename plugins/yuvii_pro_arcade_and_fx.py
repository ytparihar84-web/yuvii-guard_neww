import os
import time
import random
import asyncio
import subprocess
from PIL import Image, ImageDraw, ImageFont
from pyrogram import Client, filters, enums
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

MAFIA_LOBBIES = {}

def get_font(size: int):
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

# ==========================================
# 1. /wanted & /jail (Reply to User/Photo -> Instant Visual Poster!)
# ==========================================
@Client.on_message(filters.command(["wanted", "jail"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def wanted_jail_cmd(client: Client, message: Message):
    mode = message.command[0].lower()
    target = message.reply_to_message.from_user if (message.reply_to_message and message.reply_to_message.from_user) else message.from_user
    os.makedirs("downloads", exist_ok=True)
    av_path = f"downloads/wj_av_{target.id}.jpg"
    out_path = f"downloads/wj_out_{target.id}_{mode}.png"

    has_av = False
    if message.reply_to_message and message.reply_to_message.photo:
        await message.reply_to_message.download(file_name=av_path)
        has_av = os.path.exists(av_path)
    else:
        photos = [p async for p in client.get_chat_photos(target.id, limit=1)]
        if photos:
            await client.download_media(photos[0].file_id, file_name=av_path)
            has_av = os.path.exists(av_path)

    if not has_av:
        await message.reply_text("❌ Is user ki profile photo hidden hai! Kisi photo par reply karke try karein.")
        message.stop_propagation()

    av = Image.open(av_path).convert("RGBA").resize((360, 360))
    if mode == "wanted":
        W, H = 500, 640
        poster = Image.new("RGBA", (W, H), (222, 194, 145, 255))
        draw = ImageDraw.Draw(poster)
        draw.rectangle((18, 18, W - 18, H - 18), outline=(70, 42, 18, 255), width=6)
        draw.text((115, 36), "WANTED", fill=(65, 35, 12, 255), font=get_font(62))
        draw.text((135, 112), "DEAD OR ALIVE", fill=(95, 50, 20, 255), font=get_font(26))
        poster.paste(av, (70, 155))
        bounty = random.randint(50000, 999999)
        draw.text((110, 535), f"REWARD: ${bounty:,}", fill=(140, 20, 20, 255), font=get_font(32))
        draw.text((145, 585), (target.first_name or "OUTLAW")[:18].upper(), fill=(55, 30, 10, 255), font=get_font(22))
        poster.save(out_path, "PNG")
        await message.reply_photo(out_path, caption=f"🤠 <b>「 ᴡᴀɴᴛᴇᴅ ʙᴏᴜɴᴛʏ ᴘᴏsᴛᴇʀ 」</b> — {target.mention}")
    else:
        W, H = 420, 420
        cell = av.resize((W, H))
        draw = ImageDraw.Draw(cell)
        for x in range(35, W, 55):
            draw.rectangle((x, 0, x + 14, H), fill=(35, 38, 45, 245))
            draw.line((x + 3, 0, x + 3, H), fill=(140, 150, 165, 255), width=2)
        draw.rectangle((0, 0, W, 55), fill=(15, 15, 20, 230))
        draw.text((115, 12), "BUSTED // JAIL", fill=(255, 60, 60, 255), font=get_font(26))
        cell.save(out_path, "PNG")
        await message.reply_photo(out_path, caption=f"🚔 <b>「 ʟᴏᴄᴋᴇᴅ ᴜᴘ ɪɴ ʏᴜᴠɪɪ ᴊᴀɪʟ 」</b> — {target.mention}")

    for p in (av_path, out_path):
        if os.path.exists(p):
            os.remove(p)
    message.stop_propagation()

# ==========================================
# 2. /robot & /chipmunk — Real-Time Voice Changer (Reply to Voice/Audio)
# ==========================================
@Client.on_message(filters.command(["robot", "chipmunk"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def voice_changer_cmd(client: Client, message: Message):
    rep = message.reply_to_message
    if not rep or not (rep.voice or rep.audio):
        await message.reply_text("🤖 <b>ᴜsᴀɢᴇ :</b> Kisi voice note par reply karke <code>/robot</code> ya <code>/chipmunk</code> likhein!")
        message.stop_propagation()

    mode = message.command[0].lower()
    st = await message.reply_text(f"🎙️ <b>ᴀᴘᴘʟʏɪɴɢ {mode.upper()} ᴠᴏɪᴄᴇ ғɪʟᴛᴇʀ...</b>")
    os.makedirs("downloads", exist_ok=True)
    src = await rep.download(file_name=f"downloads/vc_in_{message.from_user.id}.ogg")
    out = f"downloads/vc_{mode}_{message.from_user.id}.ogg"

    af = "afftfilt=real='hypot(re,im)*sin(0)':imag='hypot(re,im)*cos(0)':win_size=512:overlap=0.75" if mode == "robot" else "asetrate=44100*1.45,aresample=44100"
    try:
        cmd = ["ffmpeg", "-y", "-i", src, "-af", af, "-c:a", "libopus", out]
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, lambda: subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        await st.delete()
        if os.path.exists(out):
            await message.reply_voice(out, caption=f"🎙️ <b>「 ʏᴜᴠɪɪ {mode.upper()} ᴠᴏɪᴄᴇ ᴍᴏᴅ 」</b>")
        else:
            await message.reply_text("❌ Voice filter fail ho gaya.")
    finally:
        for p in (src, out):
            if os.path.exists(p):
                os.remove(p)
    message.stop_propagation()

# ==========================================
# 3. /mafia — Live Multiplayer Mafia / Impostor Game in Group
# ==========================================
@Client.on_message(filters.command(["mafia", "impostor"], prefixes=["/", "!"]) & filters.group, group=-4)
async def mafia_lobby_cmd(client: Client, message: Message):
    cid = message.chat.id
    mid = f"{cid}_{int(time.time())}"
    MAFIA_LOBBIES[mid] = {"chat_id": cid, "host": message.from_user.id, "players": {message.from_user.id: message.from_user}, "started": False}

    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🕵️ ᴊᴏɪɴ ᴍᴀғɪᴀ (1 ᴘʟᴀʏᴇʀ)", callback_data=f"maf_join:{mid}")],
        [InlineKeyboardButton("🚀 sᴛᴀʀᴛ ɢᴀᴍᴇ (ᴍɪɴ 3)", callback_data=f"maf_start:{mid}")]
    ])
    await message.reply_text(
        f"🕵️🔪 <b>「 ʏᴜᴠɪɪ ᴍᴀғɪᴀ & ɪᴍᴘᴏsᴛᴏʀ ᴀʀᴇɴᴀ 」</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        f"👑 <b>ʜᴏsᴛ :</b> {message.from_user.mention}\n"
        f"👥 <b>ᴘʟᴀʏᴇʀs :</b> <code>1</code> (Kam se kam 3 players chahiye)\n\n"
        f"<i>Sabhi players pehle bot ko DM me /start kar lein taaki secret role mil sake!</i>",
        reply_markup=kb
    )
    message.stop_propagation()

@Client.on_callback_query(filters.regex(r"^maf_(join|start|vote):"), group=-10)
async def mafia_cb(client: Client, cq: CallbackQuery):
    parts = cq.data.split(":")
    action, mid = parts[0], parts[1]
    lobby = MAFIA_LOBBIES.get(mid)
    if not lobby:
        await cq.answer("❌ Lobby expire ho chuki hai!", show_alert=True)
        return

    if action == "maf_join":
        if lobby["started"]:
            await cq.answer("⚠️ Game pehle hi shuru ho chuka hai!", show_alert=True)
            return
        uid = cq.from_user.id
        if uid in lobby["players"]:
            await cq.answer("✅ Aap pehle se lobby me hain!", show_alert=True)
            return
        lobby["players"][uid] = cq.from_user
        cnt = len(lobby["players"])
        names = ", ".join(u.first_name for u in lobby["players"].values())
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton(f"🕵️ ᴊᴏɪɴ ᴍᴀғɪᴀ ({cnt} ᴘʟᴀʏᴇʀs)", callback_data=f"maf_join:{mid}")],
            [InlineKeyboardButton("🚀 sᴛᴀʀᴛ ɢᴀᴍᴇ (ᴍɪɴ 3)", callback_data=f"maf_start:{mid}")]
        ])
        await cq.message.edit_text(
            f"🕵️🔪 <b>「 ʏᴜᴠɪɪ ᴍᴀғɪᴀ & ɪᴍᴘᴏsᴛᴏʀ ᴀʀᴇɴᴀ 」</b>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"👥 <b>ᴘʟᴀʏᴇʀs ({cnt}) :</b> {names}\n\n"
            f"<i>Host 'Start Game' dabakar secret roles distribute karein!</i>",
            reply_markup=kb
        )
        await cq.answer("🎉 Joined Mafia Lobby!")

    elif action == "maf_start":
        if cq.from_user.id != lobby["host"]:
            await cq.answer("🚫 Sirf Host hi game start kar sakta hai!", show_alert=True)
            return
        players = list(lobby["players"].values())
        if len(players) < 3:
            await cq.answer("⚠️ Kam se kam 3 players chahiye!", show_alert=True)
            return
        lobby["started"] = True
        mafia_user = random.choice(players)
        lobby["mafia_id"] = mafia_user.id

        for p in players:
            role_txt = (
                "🔪 <b>TUM MAFIA (IMPOSTOR) HO!</b>\nGroup me aise act karo jaise tum innocent ho!"
                if p.id == mafia_user.id else
                "🕵️ <b>TUM INNOCENT DETECTIVE HO!</b>\nGroup me baatein pakad kar Mafia ko vote out karo!"
            )
            try:
                await client.send_message(p.id, f"🎭 <b>「 ʏᴜᴠɪɪ ᴍᴀғɪᴀ sᴇᴄʀᴇᴛ ʀᴏʟᴇ 」</b>\n\n{role_txt}")
            except Exception:
                pass

        vote_btns = [[InlineKeyboardButton(f"🗳️ ᴠᴏᴛᴇ : {p.first_name}", callback_data=f"maf_vote:{mid}:{p.id}")] for p in players]
        await cq.message.edit_text(
            f"🌙 <b>「 ᴍᴀғɪᴀ ɢᴀᴍᴇ sᴛᴀʀᴛᴇᴅ • ᴠᴏᴛɪɴɢ ʀᴏᴜɴᴅ 」</b>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"📩 Sabhi players ko DM me unka <b>Secret Role</b> bhej diya gaya hai!\n"
            f"🗣️ Charcha karein aur niche button dabakar <b>Mafia ko Vote Out</b> karein:",
            reply_markup=InlineKeyboardMarkup(vote_btns)
        )
        await cq.answer("🚀 Secret Roles Sent!")

    elif action == "maf_vote":
        if cq.from_user.id not in lobby["players"]:
            await cq.answer("🚫 Aap is match ke player nahi hain!", show_alert=True)
            return
        suspect_id = int(parts[2])
        suspect = lobby["players"].get(suspect_id)
        mafia_u = lobby["players"].get(lobby["mafia_id"])
        del MAFIA_LOBBIES[mid]
        if suspect_id == mafia_u.id:
            await cq.message.edit_text(
                f"🏆 <b>「 ᴄɪᴛɪᴢᴇɴs ᴡɪɴ! ᴍᴀғɪᴀ ᴄᴀᴜɢʜᴛ 」</b> 🎉\n"
                f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
                f"🔫 {cq.from_user.mention} ne asli Mafia {mafia_u.mention} ko pakad liya!"
            )
        else:
            await cq.message.edit_text(
                f"💀 <b>「 ᴍᴀғɪᴀ ᴡɪɴs! ᴡʀᴏɴɢ ᴠᴏᴛᴇ 」</b> 🔪\n"
                f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
                f"❌ Innocent {suspect.mention} ko vote out kar diya gaya!\n"
                f"👑 Asli Mafia tha: {mafia_u.mention} 😎"
            )

# ==========================================
# 4. /arcade — Interactive 3D Neon HTML5 Mini-Game Launcher
# ==========================================
@Client.on_message(filters.command(["arcade", "3dgame", "playgame"], prefixes=["/", "!"]) & ~filters.forwarded, group=-4)
async def arcade_app_cmd(client: Client, message: Message):
    os.makedirs("downloads", exist_ok=True)
    app_path = "downloads/Yuvii_3D_Neon_Arcade.html"
    html_game = """<!DOCTYPE html>
<html><head><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>Yuvii Thakur 3D Neon Arcade</title>
<style>
*{margin:0;padding:0;box-sizing:border-box;font-family:sans-serif}
body{background:#000;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;height:100vh;overflow:hidden}
h2{color:#00f3ff;letter-spacing:2px;margin-bottom:8px;text-shadow:0 0 12px #00f3ff}
#score{font-size:20px;color:#ffd700;margin-bottom:10px}
canvas{background:#070a12;border:2px solid #00f3ff;border-radius:14px;box-shadow:0 0 25px rgba(0,243,255,0.35)}
.pad{display:grid;grid-template-columns:repeat(3,65px);gap:8px;margin-top:14px}
button{background:#101726;color:#00f3ff;border:1px solid #00f3ff;border-radius:12px;height:52px;font-size:22px;font-weight:bold}
button:active{background:#00f3ff;color:#000}
</style></head><body>
<h2>YUVII NEON VIPER</h2>
<div id="score">SCORE: 0</div>
<canvas id="c" width="320" height="320"></canvas>
<div class="pad">
<div></div><button onclick="dir(0,-1)">▲</button><div></div>
<button onclick="dir(-1,0)">◀</button><button onclick="dir(0,1)">▼</button><button onclick="dir(1,0)">▶</button>
</div>
<script>
const c=document.getElementById('c'),x=c.getContext('2d');
let s=[{x:8,y:8}],dx=1,dy=0,f={x:12,y:10},sc=0;
function dir(nx,ny){if(nx!==-dx&&ny!==-dy){dx=nx;dy=ny;}}
setInterval(()=>{
let h={x:(s[0].x+dx+20)%20,y:(s[0].y+dy+20)%20};
if(s.some(p=>p.x===h.x&&p.y===h.y)){s=[{x:8,y:8}];sc=0;document.getElementById('score').innerText='SCORE: 0';return;}
s.unshift(h);
if(h.x===f.x&&h.y===f.y){sc+=10;document.getElementById('score').innerText='SCORE: '+sc;f={x:Math.floor(Math.random()*20),y:Math.floor(Math.random()*20)};}else s.pop();
x.fillStyle='#070a12';x.fillRect(0,0,320,320);
x.fillStyle='#ff007f';x.fillRect(f.x*16+2,f.y*16+2,12,12);
s.forEach((p,i)=>{x.fillStyle=i===0?'#00f3ff':'#0088aa';x.fillRect(p.x*16+1,p.y*16+1,14,14);});
},120);
</script></body></html>"""
    with open(app_path, "w", encoding="utf-8") as f:
        f.write(html_game)
    await message.reply_document(
        app_path,
        caption=(
            f"🕹️ <b>「 ʏᴜᴠɪɪ 3ᴅ ɴᴇᴏɴ ᴀʀᴄᴀᴅᴇ ᴀᴘᴘ 」</b> 👑\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
            f"📱 <i>Touch Controls ke saath Dark OLED (#000000) Mini-Game!</i>"
        )
    )
    if os.path.exists(app_path):
        os.remove(app_path)
    message.stop_propagation()
