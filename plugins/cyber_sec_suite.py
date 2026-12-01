import re
import ssl
import json
import time
import base64
import socket
import asyncio
import ipaddress
import urllib.request
import urllib.parse
from pyrogram import Client, filters
from pyrogram.types import Message

API_KEY = "AQ.Ab8RN6JeowBKuSlWz77fcJpKINPZug_b8dlI3B8JmWHi3csVDQ"
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

def to_sc(text: str) -> str:
    normal = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    sc = "ᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢ"
    return text.translate(str.maketrans(normal, sc))

def clean_host(raw: str) -> str:
    return raw.strip().replace("https://", "").replace("http://", "").split("/")[0].split(":")[0]

def clean_url(raw: str) -> str:
    u = raw.strip()
    return u if u.startswith(("http://", "https://")) else "https://" + u

# 1. /portscan [ip/domain] — Async TCP Port & Service Scanner
@Client.on_message(filters.command(["portscan", "ports", "nmap"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def portscan_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text(f"🛡️ <b>{to_sc('usage')}:</b> <code>/portscan scanme.nmap.org</code>")
        message.stop_propagation()
    host = clean_host(message.command[1])
    st = await message.reply_text(f"🛰️ <b>{to_sc('scanning ports on')}</b> <code>{host}</code>...")

    ports = {
        21: "FTP", 22: "SSH", 25: "SMTP", 53: "DNS",
        80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS",
        465: "SMTPS", 993: "IMAPS", 3306: "MYSQL", 8080: "HTTP-PROXY", 8443: "HTTPS-ALT"
    }

    async def check_port(port, name):
        try:
            conn = asyncio.open_connection(host, port)
            reader, writer = await asyncio.wait_for(conn, timeout=1.5)
            writer.close()
            await writer.wait_closed()
            return f"🟢 <b>{to_sc('port')} <code>{port}</code> ({name})</b> — <code>{to_sc('open')}</code>"
        except Exception:
            return None

    try:
        loop = asyncio.get_event_loop()
        ip_addr = await loop.run_in_executor(None, socket.gethostbyname, host)
        results = await asyncio.gather(*[check_port(p, n) for p, n in ports.items()])
        open_ports = [r for r in results if r]
        body = "\n".join(open_ports) if open_ports else f"🔴 <i>{to_sc('no common public ports open / firewall active')}</i>"
        await st.edit_text(
            f"🛰️ <b>「 {to_sc('yuvii tcp port recon')} 」</b> 🛡️\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🎯 <b>{to_sc('target')} :</b> <code>{host}</code> (<code>{ip_addr}</code>)\n\n"
            f"{body}\n\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
            f"👑 <i>{to_sc('yuvii thakur cyber suite')}</i>"
        )
    except Exception as e:
        await st.edit_text(f"❌ {to_sc('target resolve failed')}: <code>{e}</code>")
    message.stop_propagation()

# 2. /sechead [url] — Website Security Header Audit & Grade
@Client.on_message(filters.command(["sechead", "audit", "secaudit"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def sechead_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text(f"🔐 <b>{to_sc('usage')}:</b> <code>/sechead https://google.com</code>")
        message.stop_propagation()
    url = clean_url(message.command[1])
    st = await message.reply_text(f"🔐 <b>{to_sc('auditing security headers...')}</b>")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        loop = asyncio.get_event_loop()
        def fetch():
            with urllib.request.urlopen(req, timeout=8, context=CTX) as r:
                return {k.lower(): v for k, v in r.headers.items()}
        hdrs = await loop.run_in_executor(None, fetch)
        checks = [
            ("strict-transport-security", "HSTS"),
            ("content-security-policy", "CSP"),
            ("x-frame-options", "X-Frame-Options"),
            ("x-content-type-options", "X-Content-Type"),
            ("referrer-policy", "Referrer-Policy"),
            ("permissions-policy", "Permissions-Policy")
        ]
        score = 0
        lines = []
        for key, label in checks:
            if key in hdrs:
                score += 1
                lines.append(f"✅ <b>{to_sc(label)}</b> — <code>{to_sc('present')}</code>")
            else:
                lines.append(f"❌ <b>{to_sc(label)}</b> — <code>{to_sc('missing')}</code>")

        grades = {6: "A+ (EXCELLENT)", 5: "A (STRONG)", 4: "B (GOOD)", 3: "C (MODERATE)", 2: "D (WEAK)", 1: "F (POOR)", 0: "F (CRITICAL)"}
        await st.edit_text(
            f"🔐 <b>「 {to_sc('security header audit')} 」</b> 🛡️\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🌐 <b>{to_sc('url')} :</b> <code>{url}</code>\n"
            f"🏆 <b>{to_sc('security grade')} :</b> <code>{grades[score]}</code> ({score}/6)\n\n" +
            "\n".join(lines) +
            f"\n\n<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>"
        )
    except Exception as e:
        await st.edit_text(f"❌ {to_sc('audit failed')}: <code>{e}</code>")
    message.stop_propagation()

# 3. /tech [url] — Website Tech Stack & Server Fingerprinter
@Client.on_message(filters.command(["tech", "stack", "wappalyzer"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def tech_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text(f"🧬 <b>{to_sc('usage')}:</b> <code>/tech https://github.com</code>")
        message.stop_propagation()
    url = clean_url(message.command[1])
    st = await message.reply_text(f"🧬 <b>{to_sc('fingerprinting web technologies...')}</b>")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        loop = asyncio.get_event_loop()
        def scan():
            with urllib.request.urlopen(req, timeout=8, context=CTX) as r:
                return dict(r.headers), r.read(15000).decode("utf-8", errors="ignore").lower()
        hdrs, html = await loop.run_in_executor(None, scan)
        h_low = {k.lower(): v for k, v in hdrs.items()}
        server = h_low.get("server", "Hidden / Custom")
        powered = h_low.get("x-powered-by", "Not Disclosed")
        detected = []
        if "cloudflare" in server.lower() or "cf-ray" in h_low: detected.append("Cloudflare CDN/WAF")
        if "wp-content" in html: detected.append("WordPress CMS")
        if "__next" in html: detected.append("Next.js / React")
        if "vue" in html: detected.append("Vue.js")
        if "bootstrap" in html: detected.append("Bootstrap UI")
        if "tailwind" in html: detected.append("Tailwind CSS")
        if "gtag" in html or "google-analytics" in html: detected.append("Google Analytics")

        await st.edit_text(
            f"🧬 <b>「 {to_sc('web tech fingerprinter')} 」</b> ⚡\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🌐 <b>{to_sc('target')} :</b> <code>{url}</code>\n"
            f"🖥️ <b>{to_sc('web server')} :</b> <code>{server}</code>\n"
            f"⚙️ <b>{to_sc('powered by')} :</b> <code>{powered}</code>\n"
            f"📦 <b>{to_sc('detected stack')} :</b>\n<code>{', '.join(detected) if detected else 'Custom / Minimal Stack'}</code>\n\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>"
        )
    except Exception as e:
        await st.edit_text(f"❌ {to_sc('scan failed')}: <code>{e}</code>")
    message.stop_propagation()

# 4. /robots [url] — Hidden Paths & robots.txt Recon
@Client.on_message(filters.command(["robots", "hidden", "paths"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def robots_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text(f"🤖 <b>{to_sc('usage')}:</b> <code>/robots https://google.com</code>")
        message.stop_propagation()
    base = clean_url(message.command[1]).rstrip("/")
    try:
        req = urllib.request.Request(f"{base}/robots.txt", headers={"User-Agent": "Mozilla/5.0"})
        loop = asyncio.get_event_loop()
        txt = await loop.run_in_executor(None, lambda: urllib.request.urlopen(req, timeout=8, context=CTX).read().decode("utf-8", errors="ignore"))
        disallowed = [line.split(":", 1)[1].strip() for line in txt.splitlines() if line.lower().startswith("disallow:") and line.split(":", 1)[1].strip()][:18]
        sitemaps = [line.split(":", 1)[1].strip() for line in txt.splitlines() if line.lower().startswith("sitemap:")][:3]
        await message.reply_text(
            f"🤖 <b>「 {to_sc('robots.txt path recon')} 」</b> 🔍\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🚫 <b>{to_sc('disallowed paths')} :</b>\n<code>{chr(10).join(disallowed) if disallowed else 'None Found'}</code>\n\n"
            f"🗺️ <b>{to_sc('sitemaps')} :</b>\n<code>{chr(10).join(sitemaps) if sitemaps else 'None Listed'}</code>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>",
            disable_web_page_preview=True
        )
    except Exception as e:
        await message.reply_text(f"❌ <code>robots.txt</code> {to_sc('not accessible')}: <code>{e}</code>")
    message.stop_propagation()

# 5. /mac [mac_address] — Hardware Vendor & OUI Lookup
@Client.on_message(filters.command(["mac", "maclookup", "vendor"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def mac_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text(f"📟 <b>{to_sc('usage')}:</b> <code>/mac 00:1A:2B:3C:4D:5E</code>")
        message.stop_propagation()
    mac = message.command[1].strip()
    try:
        api = f"https://api.macvendors.com/{urllib.parse.quote(mac)}"
        req = urllib.request.Request(api, headers={"User-Agent": "Mozilla/5.0"})
        loop = asyncio.get_event_loop()
        vendor = await loop.run_in_executor(None, lambda: urllib.request.urlopen(req, timeout=8, context=CTX).read().decode("utf-8"))
        await message.reply_text(
            f"📟 <b>「 {to_sc('mac vendor intelligence')} 」</b>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"🔢 <b>{to_sc('mac address')} :</b> <code>{mac.upper()}</code>\n"
            f"🏭 <b>{to_sc('manufacturer')} :</b> <code>{vendor}</code>"
        )
    except Exception:
        await message.reply_text(f"❌ {to_sc('unknown mac vendor or invalid format!')}")
    message.stop_propagation()

# 6. /jwt [token] — JWT Security Token Decoder
@Client.on_message(filters.command(["jwt", "decodejwt"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def jwt_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text(f"🪪 <b>{to_sc('usage')}:</b> <code>/jwt eyJhbGciOiJIUzI1NiIs...</code>")
        message.stop_propagation()
    parts = message.command[1].strip().split(".")
    if len(parts) < 2:
        await message.reply_text(f"❌ {to_sc('invalid jwt format!')}")
        message.stop_propagation()
    try:
        def b64d(s):
            s += "=" * ((4 - len(s) % 4) % 4)
            return json.loads(base64.urlsafe_b64decode(s).decode("utf-8"))
        hdr = json.dumps(b64d(parts[0]), indent=2)
        pay = json.dumps(b64d(parts[1]), indent=2)
        await message.reply_text(
            f"🪪 <b>「 {to_sc('jwt token inspector')} 」</b> 🔐\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"📌 <b>{to_sc('header')} :</b>\n<pre>{hdr}</pre>\n\n"
            f"📦 <b>{to_sc('payload')} :</b>\n<pre>{pay[:2500]}</pre>"
        )
    except Exception as e:
        await message.reply_text(f"❌ {to_sc('jwt decode failed')}: <code>{e}</code>")
    message.stop_propagation()

# 7. /cidr [ip/mask] — Subnet & Network Calculator
@Client.on_message(filters.command(["cidr", "subnet"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def cidr_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text(f"🧮 <b>{to_sc('usage')}:</b> <code>/cidr 192.168.1.0/24</code>")
        message.stop_propagation()
    try:
        net = ipaddress.ip_network(message.command[1].strip(), strict=False)
        hosts = list(net.hosts())
        first_h = str(hosts[0]) if hosts else str(net.network_address)
        last_h = str(hosts[-1]) if hosts else str(net.broadcast_address)
        await message.reply_text(
            f"🧮 <b>「 {to_sc('ipv4 subnet calculator')} 」</b> 🌐\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"📡 <b>{to_sc('cidr block')} :</b> <code>{net}</code>\n"
            f"🔹 <b>{to_sc('network id')} :</b> <code>{net.network_address}</code>\n"
            f"🔸 <b>{to_sc('broadcast ip')} :</b> <code>{net.broadcast_address}</code>\n"
            f"🎭 <b>{to_sc('subnet mask')} :</b> <code>{net.netmask}</code>\n"
            f"👥 <b>{to_sc('usable range')} :</b> <code>{first_h} — {last_h}</code>\n"
            f"🔢 <b>{to_sc('total hosts')} :</b> <code>{net.num_addresses}</code>"
        )
    except Exception as e:
        await message.reply_text(f"❌ {to_sc('invalid cidr')}: <code>{e}</code>")
    message.stop_propagation()

# 8. /cipher [encode/decode] [shift] [text] — Caesar Cipher Tool
@Client.on_message(filters.command(["cipher", "caesar"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def cipher_cmd(client: Client, message: Message):
    if len(message.command) < 4 or not message.command[2].isdigit():
        await message.reply_text(f"🔑 <b>{to_sc('usage')}:</b> <code>/cipher encode 5 Yuvii Thakur</code>")
        message.stop_propagation()
    mode = message.command[1].lower()
    shift = int(message.command[2]) % 26
    if mode.startswith("dec"):
        shift = -shift
    txt = message.text.split(None, 3)[3]
    out = []
    for ch in txt:
        if "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 + shift) % 26 + 97))
        elif "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + shift) % 26 + 65))
        else:
            out.append(ch)
    await message.reply_text(f"🔑 <b>{to_sc('cipher result')} :</b>\n<code>{''.join(out)}</code>")
    message.stop_propagation()

# 9. /cve [software/keyword] — Live 2026 Vulnerability & CVE Intel
@Client.on_message(filters.command(["cve", "vuln", "exploit"], prefixes=["/", "!"]) & ~filters.forwarded, group=-3)
async def cve_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        await message.reply_text(f"☣️ <b>{to_sc('usage')}:</b> <code>/cve OpenSSH</code> ya <code>/cve WordPress</code>")
        message.stop_propagation()
    topic = message.text.split(None, 1)[1]
    st = await message.reply_text(f"☣️ <b>{to_sc('searching live cve database for')}</b> <code>{topic}</code>...")
    prompt = f"Current Year: 2026. List top 4 notable or recent CVEs (Common Vulnerabilities and Exposures) for '{topic}' with CVE ID, Severity, and Patch/Mitigation advice in concise Hinglish bullet points."
    body = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "tools": [{"google_search": {}}],
        "generationConfig": {"temperature": 0.5, "maxOutputTokens": 900}
    }).encode("utf-8")
    headers = {"Content-Type": "application/json", "x-goog-api-key": API_KEY.strip()}
    try:
        req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent", data=body, headers=headers)
        loop = asyncio.get_event_loop()
        def call_ai():
            with urllib.request.urlopen(req, timeout=15, context=CTX) as r:
                return json.loads(r.read().decode("utf-8"))["candidates"][0]["content"]["parts"][0]["text"].strip()
        ans = await loop.run_in_executor(None, call_ai)
        ans = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", ans)
        await st.edit_text(
            f"☣️ <b>「 {to_sc('cve & vulnerability intel')} : {to_sc(topic)} 」</b>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n{ans[:3600]}"
        )
    except Exception as e:
        await st.edit_text(f"❌ {to_sc('cve lookup error')}: <code>{e}</code>")
    message.stop_propagation()
