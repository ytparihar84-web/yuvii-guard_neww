import re
import ssl
import json
import socket
import asyncio
import datetime
import urllib.request
import urllib.parse
from pyrogram import Client, filters, enums
from pyrogram.types import Message

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

def fetch_url_sync(url, timeout=8, headers=None):
    hdrs = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as resp:
        return resp.status, resp.read().decode("utf-8", errors="ignore")

# 1. /tginfo [@username or reply] — Public Telegram User / Channel / Group Intel
@Client.on_message(filters.command(["tginfo", "tg", "idinfo"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def tg_intel_cmd(client: Client, message: Message):
    target = None
    if message.reply_to_message and message.reply_to_message.from_user:
        target = message.reply_to_message.from_user.id
    elif len(message.command) > 1:
        target = message.command[1].strip().replace("https://t.me/", "").replace("@", "")
    else:
        target = message.from_user.id

    st = await message.reply_text("🔍 <b>Telegram Public Intelligence scan ho rahi hai...</b>")
    try:
        chat = await client.get_chat(target)
        c_type = str(chat.type).split(".")[-1]
        title = getattr(chat, "title", None) or f"{getattr(chat, 'first_name', '')} {getattr(chat, 'last_name', '') or ''}".strip()
        uname = f"@{chat.username}" if getattr(chat, "username", None) else "None"
        bio = getattr(chat, "bio", None) or getattr(chat, "description", None) or "No Public Bio"
        members = getattr(chat, "members_count", None)
        dc = getattr(chat, "dc_id", None) or "Protected"
        verified = "✅ Yes" if getattr(chat, "is_verified", False) else "❌ No"
        scam = "⚠️ FLAGGED" if getattr(chat, "is_scam", False) else "✅ Clean"

        extra_line = f"👥 <b>ᴍᴇᴍʙᴇʀs :</b> <code>{members}</code>\n" if members else ""
        await st.edit_text(
            "🕵️ <b>「 ʏᴜᴠɪɪ ᴛᴇʟᴇɢʀᴀᴍ ᴏsɪɴᴛ ʀᴇᴘᴏʀᴛ 」</b>\n"
            "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🏷️ <b>ɴᴀᴍᴇ / ᴛɪᴛʟᴇ :</b> <b>{title}</b>\n"
            f"🆔 <b>ᴛᴇʟᴇɢʀᴀᴍ ɪᴅ :</b> <code>{chat.id}</code>\n"
            f"🔗 <b>ᴜsᴇʀɴᴀᴍᴇ :</b> <code>{uname}</code>\n"
            f"📂 <b>ᴇɴᴛɪᴛʏ ᴛʏᴘᴇ :</b> <code>{c_type}</code>\n"
            f"{extra_line}"
            f"🌐 <b>ᴅᴀᴛᴀ ᴄᴇɴᴛᴇʀ :</b> <code>DC-{dc}</code>\n"
            f"☑️ <b>ᴠᴇʀɪғɪᴇᴅ :</b> {verified} | <b>sᴛᴀᴛᴜs :</b> {scam}\n"
            f"📝 <b>ʙɪᴏ / ɪɴғᴏ :</b>\n<blockquote>{bio[:250]}</blockquote>\n"
            "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>"
        )
    except Exception as e:
        await st.edit_text(f"❌ Public entity nahi mili (User private ho sakta hai ya username galat hai): <code>{e}</code>")
    message.stop_propagation()

# 2. /social [username] — Multi-Platform Username Finder (Instagram, GitHub, Reddit, YouTube, etc.)
@Client.on_message(filters.command(["social", "sherlock", "username", "finduser"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def social_recon_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🔎 Example: <code>/social THAKUR_YUVII</code>")
        message.stop_propagation()
    uname = re.sub(r"[^a-zA-Z0-9._-]", "", message.command[1].replace("@", ""))
    if not uname:
        await message.reply_text("❌ Valid username dalein!")
        message.stop_propagation()

    st = await message.reply_text(f"🌐 <b>@{uname}</b> ko major social platforms par scan kar rahe hain...")
    platforms = [
        ("GitHub", f"https://api.github.com/users/{uname}", f"https://github.com/{uname}", "api"),
        ("Reddit", f"https://www.reddit.com/user/{uname}/about.json", f"https://reddit.com/u/{uname}", "api"),
        ("Telegram", f"https://t.me/{uname}", f"https://t.me/{uname}", "tg"),
        ("YouTube", f"https://www.youtube.com/@{uname}", f"https://www.youtube.com/@{uname}", "http"),
        ("Pinterest", f"https://www.pinterest.com/{uname}/", f"https://www.pinterest.com/{uname}/", "http"),
        ("Linktree", f"https://linktr.ee/{uname}", f"https://linktr.ee/{uname}", "http"),
    ]

    loop = asyncio.get_event_loop()
    results = []

    def check_site(name, check_url, profile_url, mode):
        try:
            code, body = fetch_url_sync(check_url, timeout=6)
            if mode == "tg":
                found = "tgme_page_title" in body and "If you have <strong>Telegram</strong>" not in body
            elif mode == "api":
                found = code == 200
            else:
                found = code == 200
            return f"✅ <b>{name} :</b> <a href='{profile_url}'>Found (@{uname})</a>" if found else f"❌ <b>{name} :</b> Not Found"
        except Exception:
            return f"❌ <b>{name} :</b> Not Found / Private"

    tasks = [loop.run_in_executor(None, check_site, p[0], p[1], p[2], p[3]) for p in platforms]
    results = await asyncio.gather(*tasks)
    results.insert(0, f"📸 <b>Instagram :</b> <a href='https://www.instagram.com/{uname}/'>Open @{uname} Profile</a>")

    await st.edit_text(
        f"🕵️ <b>「 ʏᴜᴠɪɪ sᴏᴄɪᴀʟ ʀᴇᴄᴏɴ : @{uname} 」</b>\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n" + "\n".join(results) + "\n\n"
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
        f"👑 <i>ᴘᴏᴡᴇʀᴇᴅ ʙʏ ʏᴜᴠɪɪ ᴏsɪɴᴛ ᴇɴɢɪɴᴇ</i>",
        disable_web_page_preview=True
    )
    message.stop_propagation()

# 3. /whois [domain] — Official ICANN RDAP Domain Registration Lookup
@Client.on_message(filters.command(["whois", "domain"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def domain_whois_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🌐 Example: <code>/whois google.com</code> ya <code>/whois telegram.org</code>")
        message.stop_propagation()
    domain = message.command[1].strip().lower().replace("https://", "").replace("http://", "").split("/")[0]
    st = await message.reply_text(f"📡 <b>{domain}</b> ka official RDAP/WHOIS record nikal rahe hain...")
    try:
        loop = asyncio.get_event_loop()
        _, raw = await loop.run_in_executor(None, fetch_url_sync, f"https://rdap.org/domain/{urllib.parse.quote(domain)}", 10)
        data = json.loads(raw)
        events = {e.get("eventAction"): e.get("eventDate", "")[:10] for e in data.get("events", [])}
        reg_date = events.get("registration", "Unknown")
        exp_date = events.get("expiration", "Unknown")
        upd_date = events.get("last changed", "Unknown")
        ns_list = [n.get("ldhName", "") for n in data.get("nameservers", [])][:4]
        registrar = "Unknown"
        for ent in data.get("entities", []):
            if "registrar" in ent.get("roles", []):
                vcard = ent.get("vcardArray", [])
                if len(vcard) > 1:
                    for item in vcard[1]:
                        if item[0] == "fn":
                            registrar = item[3]
                            break

        await st.edit_text(
            f"🌐 <b>「 ᴅᴏᴍᴀɪɴ ᴡʜᴏɪs : {domain.upper()} 」</b>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🏢 <b>ʀᴇɢɪsᴛʀᴀʀ :</b> <code>{registrar}</code>\n"
            f"📅 <b>ᴄʀᴇᴀᴛᴇᴅ ᴏɴ :</b> <code>{reg_date}</code>\n"
            f"⏳ <b>ᴇxᴘɪʀᴇs ᴏɴ :</b> <code>{exp_date}</code>\n"
            f"🔄 <b>ʟᴀsᴛ ᴜᴘᴅᴀᴛᴇᴅ :</b> <code>{upd_date}</code>\n"
            f"🖥️ <b>ɴᴀᴍᴇ sᴇʀᴠᴇʀs :</b>\n<code>{', '.join(ns_list) or 'Hidden'}</code>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>"
        )
    except Exception as e:
        await st.edit_text(f"❌ Domain WHOIS record nahi mila (Valid top-level domain dalein jaise .com, .org, .in): <code>{e}</code>")
    message.stop_propagation()

# 4. /ssl [domain] — Live SSL Certificate Inspector
@Client.on_message(filters.command(["ssl", "cert"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def ssl_check_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🔒 Example: <code>/ssl github.com</code>")
        message.stop_propagation()
    host = message.command[1].strip().replace("https://", "").replace("http://", "").split("/")[0]
    try:
        loop = asyncio.get_event_loop()
        def get_cert():
            ctx = ssl.create_default_context()
            with socket.create_connection((host, 443), timeout=7) as sock:
                with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                    return ssock.getpeercert()
        cert = await loop.run_in_executor(None, get_cert)
        issuer = dict(x[0] for x in cert.get("issuer", []))
        org = issuer.get("organizationName", "Unknown CA")
        valid_to = cert.get("notAfter", "Unknown")
        await message.reply_text(
            f"🔒 <b>「 ssʟ ᴄᴇʀᴛɪғɪᴄᴀᴛᴇ : {host} 」</b>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
            f"🏛️ <b>ɪssᴜᴇᴅ ʙʏ :</b> <code>{org}</code>\n"
            f"📅 <b>ᴠᴀʟɪᴅ ᴜɴᴛɪʟ :</b> <code>{valid_to}</code>\n"
            f"🛡️ <b>sᴛᴀᴛᴜs :</b> ✅ <b>Active & Encrypted</b>"
        )
    except Exception as e:
        await message.reply_text(f"❌ SSL check failed: <code>{e}</code>")
    message.stop_propagation()

# 5. /subdomains [domain] — Public Certificate Transparency Subdomain Finder
@Client.on_message(filters.command(["subdomains", "subs", "sub"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def subdomains_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("🛰️ Example: <code>/subdomains telegram.org</code>")
        message.stop_propagation()
    domain = message.command[1].strip().lower().replace("https://", "").replace("http://", "").split("/")[0]
    st = await message.reply_text(f"🛰️ <b>{domain}</b> ke public subdomains scan ho rahe hain...")
    try:
        url = f"https://crt.sh/?q=%25.{urllib.parse.quote(domain)}&output=json"
        loop = asyncio.get_event_loop()
        _, raw = await loop.run_in_executor(None, fetch_url_sync, url, 12)
        entries = json.loads(raw)
        subs = set()
        for item in entries:
            for name in item.get("name_value", "").splitlines():
                name = name.strip().lower()
                if name.endswith(domain) and "*" not in name:
                    subs.add(name)
        sorted_subs = sorted(subs)[:25]
        if not sorted_subs:
            await st.edit_text("❌ Koi public subdomain nahi mila.")
        else:
            await st.edit_text(
                f"🛰️ <b>「 sᴜʙᴅᴏᴍᴀɪɴs : {domain.upper()} ({len(subs)} ғᴏᴜɴᴅ) 」</b>\n"
                f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n" +
                "\n".join(f"• <code>{s}</code>" for s in sorted_subs)
            )
    except Exception as e:
        await st.edit_text(f"❌ Subdomain scan timeout/error: <code>{e}</code>")
    message.stop_propagation()

# 6. /numinfo [phone] — Legal Public Numbering Plan & Telecom Region Check
@Client.on_message(filters.command(["numinfo", "num", "phone"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def numinfo_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("📱 Example: <code>/numinfo +919876543210</code>")
        message.stop_propagation()
    raw = re.sub(r"[\s\-()]", "", message.command[1])
    if raw.startswith("0") and len(raw) == 11:
        raw = "+91" + raw[1:]
    elif len(raw) == 10 and raw.isdigit():
        raw = "+91" + raw

    if not re.match(r"^\+\d{10,15}$", raw):
        await message.reply_text("❌ Valid international format dalein (e.g. <code>+919876543210</code>)")
        message.stop_propagation()

    country = "India (+91)" if raw.startswith("+91") else ("USA/Canada (+1)" if raw.startswith("+1") else ("UK (+44)" if raw.startswith("+44") else "International"))
    prefix = raw[3:7] if raw.startswith("+91") else raw[1:5]
    await message.reply_text(
        "📱 <b>「 ᴛᴇʟᴇᴄᴏᴍ ɴᴜᴍʙᴇʀ ᴍᴇᴛᴀᴅᴀᴛᴀ 」</b>\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
        f"🔢 <b>ғᴏʀᴍᴀᴛᴛᴇᴅ :</b> <code>{raw}</code>\n"
        f"🌍 <b>ʀᴇɢɪᴏɴ :</b> <code>{country}</code>\n"
        f"📡 <b>sᴇʀɪᴇs ᴘʀᴇғɪx :</b> <code>{prefix}</code>\n"
        f"✅ <b>sᴛᴀᴛᴜs :</b> Valid Public Numbering Format"
    )
    message.stop_propagation()
