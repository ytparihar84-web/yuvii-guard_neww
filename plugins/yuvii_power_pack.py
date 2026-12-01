import os
import re
import ssl
import json
import base64
import asyncio
import subprocess
import urllib.request
from pyrogram import Client, filters, enums
from pyrogram.types import Message

API_KEY = "AQ.Ab8RN6JeowBKuSlWz77fcJpKINPZug_b8dlI3B8JmWHi3csVDQ"
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

ANTILINK_CHATS = set()
WELCOME_CHATS = set()

def call_gemini_vision(prompt_text, img_bytes, mime_type="image/jpeg"):
    b64_img = base64.b64encode(img_bytes).decode("utf-8")
    body = json.dumps({
        "contents": [{
            "role": "user",
            "parts": [
                {"text": prompt_text},
                {"inline_data": {"mime_type": mime_type, "data": b64_img}}
            ]
        }],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 2000}
    }).encode("utf-8")
    headers = {"Content-Type": "application/json", "x-goog-api-key": API_KEY.strip()}
    for model in ["gemini-2.5-flash", "gemini-2.0-flash"]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            req = urllib.request.Request(url, data=body, headers=headers)
            with urllib.request.urlopen(req, timeout=25, context=CTX) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception:
            continue
    return None

# 1. /ocr (Reply to any image/notes/screenshot -> Extract Clean Text)
@Client.on_message(filters.command(["ocr", "readimg", "imgtext"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def ocr_cmd(client: Client, message: Message):
    rep = message.reply_to_message
    if not rep or not (rep.photo or (rep.document and rep.document.mime_type and rep.document.mime_type.startswith("image/"))):
        await message.reply_text("📸 Kisi bhi photo, book page, ya screenshot par reply karke <code>/ocr</code> likhein!")
        message.stop_propagation()
    st = await message.reply_text("🔍 <b>ɪᴍᴀɢᴇ sᴇ ᴛᴇxᴛ ɴɪᴋᴀʟᴀ ᴊᴀ ʀᴀʜᴀ ʜᴀɪ...</b>")
    os.makedirs("downloads", exist_ok=True)
    path = await rep.download(file_name=f"downloads/ocr_{message.from_user.id}.jpg")
    try:
        with open(path, "rb") as f:
            img_data = f.read()
        loop = asyncio.get_event_loop()
        txt = await loop.run_in_executor(None, call_gemini_vision, "Extract all visible text from this image accurately, preserving bullet points and structure. Output ONLY the extracted text.", img_data)
        await st.delete()
        if txt:
            await message.reply_text(f"📝 <b>「 ʏᴜᴠɪɪ ᴠɪsɪᴏɴ ᴏᴄʀ ᴇxᴛʀᴀᴄᴛ 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{txt[:3800]}")
        else:
            await message.reply_text("❌ Image se text read nahi ho paya.")
    finally:
        if os.path.exists(path):
            os.remove(path)
    message.stop_propagation()

# 2. /imgsolve (Reply to Math/Physics/Chemistry Question Photo -> Step-by-Step Solution)
@Client.on_message(filters.command(["imgsolve", "photosolve", "scanq"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def imgsolve_cmd(client: Client, message: Message):
    rep = message.reply_to_message
    if not rep or not (rep.photo or (rep.document and rep.document.mime_type and rep.document.mime_type.startswith("image/"))):
        await message.reply_text("🧮 Question ki photo par reply karke <code>/imgsolve</code> likhein!")
        message.stop_propagation()
    st = await message.reply_text("🧠 <b>ǫᴜᴇsᴛɪᴏɴ ᴘʜᴏᴛᴏ sᴄᴀɴ ʜᴏ ʀᴀʜɪ ʜᴀɪ...</b>")
    os.makedirs("downloads", exist_ok=True)
    path = await rep.download(file_name=f"downloads/q_{message.from_user.id}.jpg")
    try:
        with open(path, "rb") as f:
            img_data = f.read()
        prompt = "Read the question in this image and solve it step-by-step in clear, easy-to-understand Hindi/Hinglish with the final answer highlighted."
        loop = asyncio.get_event_loop()
        ans = await loop.run_in_executor(None, call_gemini_vision, prompt, img_data)
        await st.delete()
        if ans:
            ans = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", ans)
            await message.reply_text(f"✅ <b>「 ʏᴜᴠɪɪ ᴠɪsɪᴏɴ sᴏʟᴠᴇʀ 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{ans[:3800]}")
        else:
            await message.reply_text("❌ Sawal solve nahi ho paya.")
    finally:
        if os.path.exists(path):
            os.remove(path)
    message.stop_propagation()

# 3. /pdf [title] (Reply to any text/notes -> Instant Study PDF Document)
def build_simple_pdf(title: str, body: str, out_path: str):
    # Pure Python clean multi-line PDF generator (Zero external dependency!)
    clean_lines = [f"YUVII THAKUR VIP STUDY NOTES - {title.upper()}", "=" * 52, ""]
    for para in body.splitlines():
        para = para.encode("latin-1", "replace").decode("latin-1")
        while len(para) > 78:
            clean_lines.append(para[:78])
            para = para[78:]
        clean_lines.append(para)

    pages = [clean_lines[i:i+45] for i in range(0, len(clean_lines), 45)] or [["Empty"]]
    objects = []
    # 1: Catalog, 2: Pages, 3: Font
    objects.append(b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n")
    page_kids = []
    obj_num = 4
    page_objs = []
    for p_lines in pages:
        stream_cmds = ["BT /F1 11 Tf 40 790 Td 15 TL"]
        for line in p_lines:
            esc = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            stream_cmds.append(f"({esc}) Tj T*")
        stream_cmds.append("ET")
        stream_bytes = "\n".join(stream_cmds).encode("latin-1")
        p_id = obj_num
        c_id = obj_num + 1
        obj_num += 2
        page_kids.append(f"{p_id} 0 R")
        page_objs.append(f"{p_id} 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents {c_id} 0 R /Resources << /Font << /F1 3 0 R >> >> >> endobj\n".encode("latin-1"))
        page_objs.append(f"{c_id} 0 obj << /Length {len(stream_bytes)} >> stream\n".encode("latin-1") + stream_bytes + b"\nendstream endobj\n")

    objects.append(f"2 0 obj << /Type /Pages /Kids [{' '.join(page_kids)}] /Count {len(page_kids)} >> endobj\n".encode("latin-1"))
    objects.append(b"3 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Courier >> endobj\n")
    objects.extend(page_objs)

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)
    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    pdf.extend(f"trailer << /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF".encode("latin-1"))
    with open(out_path, "wb") as f:
        f.write(pdf)

@Client.on_message(filters.command(["pdf", "makepdf", "topdf"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def make_pdf_cmd(client: Client, message: Message):
    title = message.text.split(None, 1)[1] if len(message.command) > 1 else "Study_Notes"
    content = message.reply_to_message.text if (message.reply_to_message and message.reply_to_message.text) else ""
    if not content:
        await message.reply_text("📄 Kisi bhi notes ya message par reply karke <code>/pdf My_Notes</code> likhein!")
        message.stop_propagation()
    os.makedirs("downloads", exist_ok=True)
    safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", title)[:30]
    pdf_path = f"downloads/{safe_name}.pdf"
    build_simple_pdf(title, content, pdf_path)
    await message.reply_document(pdf_path, caption=f"📄 <b>{title}</b>\n👑 <i>ɢᴇɴᴇʀᴀᴛᴇᴅ ʙʏ ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ sᴜɪᴛᴇ</i>")
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
    message.stop_propagation()

# 4. /sticker (Reply to any photo -> Instant Telegram Sticker via FFmpeg)
@Client.on_message(filters.command(["sticker", "kang", "tosticker"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def sticker_cmd(client: Client, message: Message):
    rep = message.reply_to_message
    if not rep or not rep.photo:
        await message.reply_text("🎨 Kisi photo par reply karke <code>/sticker</code> likhein!")
        message.stop_propagation()
    os.makedirs("downloads", exist_ok=True)
    src = await rep.download(file_name=f"downloads/st_{message.from_user.id}.jpg")
    webp = f"downloads/st_{message.from_user.id}.webp"
    try:
        subprocess.run(["ffmpeg", "-y", "-i", src, "-vf", "scale=512:512:force_original_aspect_ratio=decrease", webp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(webp):
            await message.reply_sticker(webp)
    finally:
        for p in (src, webp):
            if os.path.exists(p):
                os.remove(p)
    message.stop_propagation()

# 5. /antilink & /welcome Group Protection
@Client.on_message(filters.command(["antilink", "welcome"], prefixes=["/", "!"]) & filters.group, group=-3)
async def group_guard_toggle(client: Client, message: Message):
    mem = await client.get_chat_member(message.chat.id, message.from_user.id)
    if mem.status not in [enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.OWNER]:
        await message.reply_text("❌ Sirf Group Admins hi ye setting badal sakte hain!")
        message.stop_propagation()
    cmd = message.command[0].lower()
    arg = message.command[1].lower() if len(message.command) > 1 else "on"
    target_set = ANTILINK_CHATS if cmd == "antilink" else WELCOME_CHATS
    if arg == "off":
        target_set.discard(message.chat.id)
        await message.reply_text(f"🔕 <b>{cmd.upper()}</b> is group me <b>OFF</b> kar diya gaya hai!")
    else:
        target_set.add(message.chat.id)
        await message.reply_text(f"🛡️ <b>{cmd.upper()}</b> is group me <b>ON</b> kar diya gaya hai!")
    message.stop_propagation()

@Client.on_message(filters.group & filters.text & ~filters.forwarded, group=1)
async def enforce_antilink(client: Client, message: Message):
    if message.chat.id not in ANTILINK_CHATS or not message.from_user:
        return
    if re.search(r"(https?://|t\.me/|www\.)", message.text, re.IGNORECASE):
        try:
            mem = await client.get_chat_member(message.chat.id, message.from_user.id)
            if mem.status not in [enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.OWNER]:
                await message.delete()
                await message.reply_text(f"🚫 {message.from_user.mention}, is group me external links bhejna mana hai!")
        except Exception:
            pass

@Client.on_message(filters.group & filters.new_chat_members, group=1)
async def royal_welcome_member(client: Client, message: Message):
    if message.chat.id not in WELCOME_CHATS:
        return
    for m in message.new_chat_members:
        if not m.is_bot:
            await message.reply_text(
                f"👑 <b>ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ {message.chat.title}</b> ❄️\n"
                f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
                f"✨ ʜᴇʏ {m.mention}, ɢʀᴏᴜᴘ ᴍᴇ ᴀᴀᴘᴋᴀ sᴡᴀɢᴀᴛ ʜᴀɪ!\n"
                f"🛡️ <i>ᴘᴏᴡᴇʀᴇᴅ ʙʏ ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ (@THAKUR_YUVII)</i>"
            )
