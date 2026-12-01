import re
import ssl
import json
import asyncio
import urllib.request
import urllib.parse
import yt_dlp
from pyrogram import Client, filters, enums
from pyrogram.types import Message
from pyrogram.errors import FloodWait

API_KEY = "AQ.Ab8RN6JeowBKuSlWz77fcJpKINPZug_b8dlI3B8JmWHi3csVDQ"
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

ACTIVE_QUIZ_CHATS = set()

def call_gemini_study(prompt_text, max_tokens=2048):
    payload = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": prompt_text}]}],
        "tools": [{"google_search": {}}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": max_tokens}
    }).encode("utf-8")

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": API_KEY.strip()
    }

    for model in ["gemini-2.5-flash", "gemini-2.0-flash"]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            req = urllib.request.Request(url, data=payload, headers=headers)
            with urllib.request.urlopen(req, timeout=25, context=CTX) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception as e:
            print(f"[Study AI {model} Error]: {e}")
            continue
    return None

def generate_quiz_json(topic, count):
    count = max(1, min(50, count))
    prompt = (
        f"Generate exactly {count} high-quality exam-level Multiple Choice Questions (MCQs) on the topic: '{topic}'. "
        "Language: Natural Hindi/Hinglish (easy to understand for Indian students). "
        "STRICT RULES:\n"
        "1. Return ONLY a valid JSON array. No markdown ```json tags, no extra text.\n"
        "2. Each object must have: 'q' (question max 250 chars), 'options' (array of 4 strings, each max 90 chars), "
        "'ans' (integer 0 to 3 for correct option), 'exp' (short 1-line explanation max 150 chars).\n"
        'Example: [{"q":"Bharat ki rajdhani kya hai?","options":["Mumbai","New Delhi","Kolkata","Chennai"],"ans":1,"exp":"New Delhi 1911 me rajdhani bani."}]'
    )
    # Batch in chunks of 15 if count > 15 so Gemini never cuts off JSON
    all_questions = []
    remaining = count
    while remaining > 0:
        batch_n = min(15, remaining)
        batch_prompt = prompt.replace(f"exactly {count}", f"exactly {batch_n}")
        if all_questions:
            batch_prompt += f"\nDo NOT repeat these questions: {[x['q'][:40] for x in all_questions[-10:]]}"
        raw = call_gemini_study(batch_prompt, max_tokens=4096)
        if not raw:
            break
        raw = re.sub(r"^```json\s*|\s*```$", "", raw.strip())
        m = re.search(r"\[.*\]", raw, re.DOTALL)
        if m:
            try:
                items = json.loads(m.group(0))
                for it in items:
                    if isinstance(it.get("options"), list) and len(it["options"]) == 4:
                        all_questions.append(it)
            except:
                pass
        remaining -= batch_n
    return all_questions[:count]

def extract_youtube_text(yt_url):
    opts = {
        "quiet": True,
        "skip_download": True,
        "writesubtitles": True,
        "writeautomaticsub": True,
        "subtitleslangs": ["hi", "en"]
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(yt_url, download=False)
        title = info.get("title", "YouTube Video")
        desc = (info.get("description") or "")[:1500]
        subs_text = ""
        req_subs = info.get("requested_subtitles") or {}
        for lang in ["hi", "en"]:
            if lang in req_subs and req_subs[lang].get("url"):
                try:
                    req = urllib.request.Request(req_subs[lang]["url"], headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=8, context=CTX) as r:
                        raw_sub = r.read().decode("utf-8", errors="ignore")
                        clean = re.sub(r"<[^>]+>|WEBVTT|Kind:.*|Language:.*|\d{2}:\d{2}:\d{2}\.\d{3} --> .*", " ", raw_sub)
                        clean = re.sub(r"\s+", " ", clean).strip()
                        subs_text = clean[:8000]
                        break
                except:
                    pass
        return title, desc, subs_text

async def send_long_html(message: Message, text: str):
    # Convert basic markdown bold to HTML bold
    text = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", text)
    for i in range(0, len(text), 3800):
        await message.reply_text(text[i:i+3800], disable_web_page_preview=True)
        await asyncio.sleep(0.5)

# 1. Interactive Quiz Generator (/cquiz + Natural "create a ... quizzes")
async def run_quiz_session(client: Client, message: Message, topic: str, count: int):
    chat_id = message.chat.id
    if chat_id in ACTIVE_QUIZ_CHATS:
        await message.reply_text("⏳ Is chat me pehle se ek quiz series chal rahi hai! Rokne ke liye <code>/stopquiz</code> likhein.")
        return

    if count > 50:
        count = 50
        await message.reply_text("⚠️ Server load bachane ke liye maximum <b>50 quizzes</b> hi banayenge!")

    status = await message.reply_text(
        f"🧠 <b>「 ʏᴜᴠɪɪ ᴇxᴀᴍ ǫᴜɪᴢ ɢᴇɴᴇʀᴀᴛᴏʀ 」</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
        f"📚 <b>ᴛᴏᴘɪᴄ :</b> {topic}\n"
        f"🔢 <b>ǫᴜᴇsᴛɪᴏɴs :</b> {count} (Max 50)\n\n"
        f"⏳ <i>ǫᴜᴇsᴛɪᴏɴs ᴛᴀɪʏᴀᴀʀ ʜᴏ ʀᴀʜᴇ ʜᴀɪɴ, 10-15 sᴇᴄᴏɴᴅ ʀᴜᴋᴇɪɴ...</i>"
    )

    loop = asyncio.get_event_loop()
    questions = await loop.run_in_executor(None, generate_quiz_json, topic, count)

    if not questions:
        await status.edit_text("❌ Questions generate karne me dikkat aayi, thoda simple topic likh kar try karein!")
        return

    ACTIVE_QUIZ_CHATS.add(chat_id)
    await status.edit_text(f"✅ <b>{len(questions)} ǫᴜɪᴢᴢᴇs ʀᴇᴀᴅʏ!</b> Shuru ho raha hai... (Rokne ke liye <code>/stopquiz</code>)")

    sent = 0
    try:
        for idx, item in enumerate(questions, 1):
            if chat_id not in ACTIVE_QUIZ_CHATS:
                break
            q_text = f"Q{idx}/{len(questions)}. {item['q']}"[:295]
            opts = [str(o)[:98] for o in item["options"]]
            ans_id = int(item.get("ans", 0))
            if ans_id not in [0, 1, 2, 3]:
                ans_id = 0
            exp = str(item.get("exp", ""))[:195]
            try:
                await client.send_poll(
                    chat_id=chat_id,
                    question=q_text,
                    options=opts,
                    type=enums.PollType.QUIZ,
                    correct_option_id=ans_id,
                    explanation=exp,
                    is_anonymous=False
                )
                sent += 1
                await asyncio.sleep(1.8)
            except FloodWait as fw:
                await asyncio.sleep(fw.value + 1)
            except Exception as e:
                print(f"[Poll Send Error]: {e}")
                continue
    finally:
        ACTIVE_QUIZ_CHATS.discard(chat_id)

    await client.send_message(
        chat_id,
        f"🏆 <b>「 ǫᴜɪᴢ sᴇssɪᴏɴ ᴄᴏᴍᴘʟᴇᴛᴇ 」</b>\n"
        f"📚 <b>ᴛᴏᴘɪᴄ :</b> {topic}\n"
        f"✅ <b>ᴛᴏᴛᴀʟ ǫᴜɪᴢᴢᴇs sᴇɴᴛ :</b> {sent}/{len(questions)}\n"
        f"👑 <i>ᴘᴏᴡᴇʀᴇᴅ ʙʏ ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ᴠɪᴘ</i>"
    )

@Client.on_message(filters.command(["cquiz", "makequiz", "studyquiz"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def cquiz_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text(
            "📝 <b>Usage:</b> <code>/cquiz [topic] [count 1-50]</code>\n"
            "Example: <code>/cquiz 12th class chemistry 10</code>\n"
            "Ya likhein: <code>create a gk gs 15 quizzes</code>"
        )
        message.stop_propagation()
    raw = message.text.split(None, 1)[1].strip()
    m = re.search(r"\b(\d+)\b", raw)
    count = int(m.group(1)) if m else 10
    topic = re.sub(r"\b\d+\b", "", raw).strip() or "General Knowledge"
    await run_quiz_session(client, message, topic, count)
    message.stop_propagation()

@Client.on_message(filters.command("stopquiz", prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def stopquiz_cmd(client: Client, message: Message):
    if message.chat.id in ACTIVE_QUIZ_CHATS:
        ACTIVE_QUIZ_CHATS.discard(message.chat.id)
        await message.reply_text("🛑 <b>ǫᴜɪᴢ sᴇssɪᴏɴ ʀᴏᴋ ᴅɪ ɢᴀʏɪ ʜᴀɪ!</b>")
    else:
        await message.reply_text("ℹ️ Abhi koi quiz series nahi chal rahi hai.")
    message.stop_propagation()

# Natural Language Trigger: "create a 12th class chemistry 10 quizzes" / "create a gk gs 10"
@Client.on_message(filters.regex(r"(?i)^create\s+(?:a\s+)?(.+)$") & ~filters.forwarded, group=-1)
async def natural_create_quiz(client: Client, message: Message):
    body = message.matches[0].group(1).strip()
    body = re.sub(r"(?i)\b(quiz|quizzes|question|questions|mcq|mcqs)\b", "", body).strip()
    m = re.search(r"\b(\d+)\b", body)
    count = int(m.group(1)) if m else 10
    topic = re.sub(r"\b\d+\b", "", body).strip() or "GK GS"
    await run_quiz_session(client, message, topic, count)
    message.stop_propagation()

# 2. Smart Study Notes (/notes [topic])
@Client.on_message(filters.command(["notes", "note"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def notes_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("📚 Example: <code>/notes Mughal Empire</code> ya <code>/notes Electrochemistry Class 12</code>")
        message.stop_propagation()
    topic = message.text.split(None, 1)[1]
    st = await message.reply_text(f"✍️ <b>{topic}</b> ke exam-oriented notes ban rahe hain...")
    prompt = (
        f"Create crisp, structured, exam-oriented study notes in Hinglish/Hindi on: '{topic}'. "
        "Include: 1) Short Overview, 2) Key Points & Bullet Facts, 3) Important Dates/Formulas/Tricks, 4) 3 Expected Exam Questions. "
        "Keep it clean and well-formatted."
    )
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, call_gemini_study, prompt, 2500)
    await st.delete()
    if res:
        await send_long_html(message, f"📚 <b>「 sᴍᴀʀᴛ ɴᴏᴛᴇs : {topic.upper()} 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{res}")
    else:
        await message.reply_text("❌ Notes generate nahi ho paye, dobara try karein.")
    message.stop_propagation()

# 3. YouTube Video Summary & Notes (/ytsum [link])
@Client.on_message(filters.command(["ytsum", "ytsummary", "ytnotes"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def ytsum_cmd(client: Client, message: Message):
    text_src = message.text.split(None, 1)[1] if len(message.command) > 1 else (message.reply_to_message.text if message.reply_to_message else "")
    m = re.search(r"(https?://(?:www\.)?(?:youtube\.com|youtu\.be)/\S+)", text_src or "")
    if not m:
        await message.reply_text("🎥 YouTube video ka link bhejein! Example:\n<code>/ytsum [https://youtu.be/](https://youtu.be/)...</code>")
        message.stop_propagation()

    yt_url = m.group(1)
    st = await message.reply_text("🎬 <b>ʏᴏᴜᴛᴜʙᴇ ᴠɪᴅᴇᴏ ᴀɴᴀʟʏᴢᴇ ʜᴏ ʀᴀʜɪ ʜᴀɪ...</b>\n<i>Transcript aur summary nikal rahe hain...</i>")
    loop = asyncio.get_event_loop()
    try:
        title, desc, subs = await loop.run_in_executor(None, extract_youtube_text, yt_url)
        content_data = subs if subs else desc
        prompt = (
            f"Analyze this YouTube video and create complete Hinglish study notes & summary.\n"
            f"Video Title: {title}\n"
            f"Transcript/Description: {content_data}\n\n"
            "Format:\n1) 🎯 Video Ka Saar (Summary)\n2) 📌 Important Key Points (Bullets)\n3) 📝 Exam/Revision Notes\n4) 💡 Key Takeaway"
        )
        summary = await loop.run_in_executor(None, call_gemini_study, prompt, 2500)
        await st.delete()
        if summary:
            await send_long_html(message, f"🎥 <b>「 ʏᴏᴜᴛᴜʙᴇ ɴᴏᴛᴇs & sᴜᴍᴍᴀʀʏ 」</b>\n📌 <b>Title:</b> {title}\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{summary}")
        else:
            await message.reply_text("❌ Summary generate karne me error aaya.")
    except Exception as e:
        await st.edit_text(f"❌ Video read nahi ho payi: {e}")
    message.stop_propagation()

# 4. GK / GS One-Liner Booster (/gk [topic])
@Client.on_message(filters.command(["gk", "gs", "oneliner"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def gk_booster_cmd(client: Client, message: Message):
    topic = message.text.split(None, 1)[1] if len(message.command) > 1 else "SSC CGL & Railway Important GK/GS"
    st = await message.reply_text(f"⚡ <b>{topic}</b> ke Top 15 One-Liners nikal rahe hain...")
    prompt = (
        f"Give 15 most repeated & important competitive exam (SSC/UPSSSC/Railway) One-Liner Questions with direct answers in Hindi/Hinglish on: '{topic}'. "
        "Format cleanly as numbered list: 1. Question — Answer"
    )
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, call_gemini_study, prompt, 2000)
    await st.delete()
    if res:
        await send_long_html(message, f"🔥 <b>「 ɢᴋ/ɢs ᴏɴᴇ-ʟɪɴᴇʀs : {topic.upper()} 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{res}")
    message.stop_propagation()

# 5. Formula Sheet (/formula [chapter])
@Client.on_message(filters.command(["formula", "formulas"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def formula_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("📐 Example: <code>/formula Trigonometry</code> ya <code>/formula Physics Electrostatics</code>")
        message.stop_propagation()
    topic = message.text.split(None, 1)[1]
    st = await message.reply_text(f"📐 <b>{topic}</b> ke saare formulas taiyaar ho rahe hain...")
    prompt = f"List all important formulas, units, and short tricks for '{topic}' in clean, easy-to-read text format (no complex LaTeX symbols, use normal readable math symbols)."
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, call_gemini_study, prompt, 2000)
    await st.delete()
    if res:
        await send_long_html(message, f"📐 <b>「 ғᴏʀᴍᴜʟᴀ sʜᴇᴇᴛ : {topic.upper()} 」</b>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{res}")
    message.stop_propagation()

# 6. Revision Flashcards (/flash [topic])
@Client.on_message(filters.command(["flash", "flashcard", "revise"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def flash_cmd(client: Client, message: Message):
    topic = message.text.split(None, 1)[1] if len(message.command) > 1 else "Indian History & Polity"
    st = await message.reply_text(f"🃏 <b>{topic}</b> ke Revision Flashcards ban rahe hain...")
    prompt = (
        f"Create 10 rapid-fire revision Q&A flashcards on '{topic}' in Hinglish. "
        "Format each line strictly as: <b>Q1:</b> Question? | <b>Ans:</b> <tg-spoiler>Answer</tg-spoiler>"
    )
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, call_gemini_study, prompt, 1800)
    await st.delete()
    if res:
        await send_long_html(message, f"🃏 <b>「 ʀᴇᴠɪsɪᴏɴ ғʟᴀsʜᴄᴀʀᴅs : {topic.upper()} 」</b>\n<i>(Answer dekhne ke liye black box par tap karein)</i>\n<code>━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{res}")
    message.stop_propagation()

# 7. Pomodoro Study Timer (/timer [minutes])
@Client.on_message(filters.command(["timer", "pomodoro", "study"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def timer_cmd(client: Client, message: Message):
    mins = 25
    if len(message.command) > 1 and message.command[1].isdigit():
        mins = max(1, min(180, int(message.command[1])))
    user_mention = message.from_user.mention
    await message.reply_text(
        f"⏱️ <b>「 sᴛᴜᴅʏ ᴛɪᴍᴇʀ sᴛᴀʀᴛᴇᴅ 」</b>\n"
        f"👤 <b>sᴛᴜᴅᴇɴᴛ :</b> {user_mention}\n"
        f"⏳ <b>ᴅᴜʀᴀᴛɪᴏɴ :</b> <code>{mins} Minutes</code>\n\n"
        f"🔥 <i>Phone side me rakho aur full focus se padhai karo! Time poora hote hi main alert karunga.</i>"
    )
    async def wait_and_alert():
        await asyncio.sleep(mins * 60)
        try:
            await client.send_message(
                message.chat.id,
                f"⏰ <b>ᴛɪᴍᴇ ᴜᴘ!</b> {user_mention}\n\n"
                f"✅ Aapka <b>{mins} minutes</b> ka study session poora ho gaya hai! Ab 5 minute ka break le lo! 🎉☕"
            )
        except:
            pass
    asyncio.create_task(wait_and_alert())
    message.stop_propagation()

# 8. Study Menu Command (/studyhelp)
@Client.on_message(filters.command(["studyhelp", "padhai"], prefixes=["/", "!"]) & ~filters.forwarded, group=-1)
async def study_help_cmd(client: Client, message: Message):
    await message.reply_text(
        "🎓 <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ • sᴛᴜᴅʏ & ᴇxᴀᴍ sᴜɪᴛᴇ 」</b> 🎓\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
        "🧠 <b>1. ʟɪᴠᴇ ǫᴜɪᴢ ᴘᴏʟʟs (ᴍᴀx 50) :</b>\n"
        "• <code>/cquiz 12th chemistry 10</code>\n"
        "• Ya seedha likhein: <i>create a gk gs 15 quizzes</i>\n"
        "• Rokne ke liye: <code>/stopquiz</code>\n\n"
        "📚 <b>2. ᴇxᴀᴍ ɴᴏᴛᴇs :</b>\n"
        "• <code>/notes Mughal Empire</code>\n\n"
        "🎥 <b>3. ʏᴏᴜᴛᴜʙᴇ ᴠɪᴅᴇᴏ sᴜᴍᴍᴀʀʏ & ɴᴏᴛᴇs :</b>\n"
        "• <code>/ytsum [YouTube Video Link]</code>\n\n"
        "⚡ <b>4. ɢᴋ/ɢs ᴏɴᴇ-ʟɪɴᴇʀs :</b>\n"
        "• <code>/gk Indian Polity</code>\n\n"
        "📐 <b>5. ғᴏʀᴍᴜʟᴀ sʜᴇᴇᴛ :</b>\n"
        "• <code>/formula Trigonometry</code>\n\n"
        "🃏 <b>6. sᴘᴏɪʟᴇʀ ғʟᴀsʜᴄᴀʀᴅs :</b>\n"
        "• <code>/flash General Science</code>\n\n"
        "⏱️ <b>7. ғᴏᴄᴜs sᴛᴜᴅʏ ᴛɪᴍᴇʀ :</b>\n"
        "• <code>/timer 45</code>\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>"
    )
    message.stop_propagation()
