from pyrogram import Client, filters
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup

def get_clean_study_help3():
    return (
        "🎓 <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ • sᴛᴜᴅʏ & ᴇxᴀᴍ sᴜɪᴛᴇ (ʜᴇʟᴘ 3) 」</b> 👑\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"

        "📝 <b>1. ʟɪᴠᴇ ǫᴜɪᴢ, ᴘʏǫs & ɴᴏᴛᴇs :</b>\n\n"
        "  • <code>/cquiz [ᴛᴏᴘɪᴄ] [1-50]</code>\n"
        "    ╰ <i>ʟɪᴠᴇ ɪɴᴛᴇʀᴀᴄᴛɪᴠᴇ ᴛᴇʟᴇɢʀᴀᴍ ǫᴜɪᴢ ᴘᴏʟʟs</i>\n\n"
        "  • <code>/notes [ᴛᴏᴘɪᴄ]</code> • <code>/gk [ᴛᴏᴘɪᴄ]</code>\n"
        "    ╰ <i>ᴇxᴀᴍ-ᴏʀɪᴇɴᴛᴇᴅ sʜᴏʀᴛ ɴᴏᴛᴇs & ᴛᴏᴘ 15 ɢᴋ ᴏɴᴇ-ʟɪɴᴇʀs</i>\n\n"
        "  • <code>/pyq [ᴇxᴀᴍ/ᴛᴏᴘɪᴄ]</code> • <code>/formula [ᴄʜᴀᴘᴛᴇʀ]</code>\n"
        "    ╰ <i>ᴘʀᴇᴠɪᴏᴜs ʏᴇᴀʀ ǫᴜᴇsᴛɪᴏɴs & ғᴏʀᴍᴜʟᴀ sʜᴇᴇᴛ</i>\n\n"
        "  • <code>/flash [ᴛᴏᴘɪᴄ]</code> • <code>/timer [ᴍɪɴᴜᴛᴇs]</code>\n"
        "    ╰ <i>sᴘᴏɪʟᴇʀ ʀᴇᴠɪsɪᴏɴ ғʟᴀsʜᴄᴀʀᴅs & ғᴏᴄᴜs ᴛɪᴍᴇʀ</i>\n\n"

        "📸 <b>2. ᴠɪsɪᴏɴ ᴀɪ ᴘʜᴏᴛᴏ sᴏʟᴠᴇʀ & ᴘᴅғ ᴍᴀᴋᴇʀ :</b>\n\n"
        "  • <code>/imgsolve</code> (ʀᴇᴘʟʏ ᴛᴏ ǫᴜᴇsᴛɪᴏɴ ᴘʜᴏᴛᴏ)\n"
        "    ╰ <i>sᴏʟᴠᴇ ᴍᴀᴛʜ & sᴄɪᴇɴᴄᴇ ᴘʜᴏᴛᴏs sᴛᴇᴘ-ʙʏ-sᴛᴇᴘ</i>\n\n"
        "  • <code>/ocr</code> (ʀᴇᴘʟʏ ᴛᴏ ᴘʜᴏᴛᴏ) • <code>/pdf [ᴛɪᴛʟᴇ]</code> (ʀᴇᴘʟʏ ᴛᴇxᴛ)\n"
        "    ╰ <i>ᴇxᴛʀᴀᴄᴛ ɴᴏᴛᴇs ғʀᴏᴍ ɪᴍᴀɢᴇ & ɢᴇɴᴇʀᴀᴛᴇ sᴛᴜᴅʏ ᴘᴅғ</i>\n\n"
        "  • <code>/ytsum [ʏᴛ_ʟɪɴᴋ]</code> • <code>/podcast [ᴛᴏᴘɪᴄ]</code>\n"
        "    ╰ <i>ʏᴏᴜᴛᴜʙᴇ ʟᴇᴄᴛᴜʀᴇ sᴜᴍᴍᴀʀʏ & ᴀᴜᴅɪᴏ ʀᴇᴠɪsɪᴏɴ</i>\n\n"

        "📖 <b>3. ᴅᴏᴜʙᴛ sᴏʟᴠᴇʀ & ᴇɴɢʟɪsʜ ʙᴏᴏsᴛᴇʀ :</b>\n\n"
        "  • <code>/solve [ǫᴜᴇsᴛɪᴏɴ]</code> • <code>/diff [ᴀ ᴠs ʙ]</code>\n"
        "    ╰ <i>sᴛᴇᴘ-ʙʏ-sᴛᴇᴘ ᴅᴏᴜʙᴛ sᴏʟᴠᴇʀ & ᴄᴏᴍᴘᴀʀɪsᴏɴ</i>\n\n"
        "  • <code>/vocab</code> • <code>/define [ᴡᴏʀᴅ]</code> • <code>/essay [ᴛᴏᴘɪᴄ]</code>\n"
        "    ╰ <i>ᴅᴀɪʟʏ s sᴄ ᴠᴏᴄᴀʙ ᴛʀɪᴄᴋs, ᴍᴇᴀɴɪɴɢ & ᴇssᴀʏ ᴡʀɪᴛᴇʀ</i>\n\n"

        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
        "👑 <i>ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ᴏs • ᴀᴄᴀᴅᴇᴍɪᴄ & s sᴄ ᴇᴅɪᴛɪᴏɴ</i>"
    )

def get_clean_cyber_help4():
    return (
        "🛡️ <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ • ᴄʏʙᴇʀ sᴇᴄᴜʀɪᴛʏ & ᴏsɪɴᴛ (ʜᴇʟᴘ 4) 」</b> 👑\n"
        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"

        "🕵️ <b>1. ᴘᴜʙʟɪᴄ ᴏsɪɴᴛ & ɪɴᴛᴇʟʟɪɢᴇɴᴄᴇ :</b>\n\n"
        "  • <code>/tginfo [@ᴜsᴇʀ/ʀᴇᴘʟʏ]</code> • <code>/social [ᴜsᴇʀɴᴀᴍᴇ]</code>\n"
        "    ╰ <i>ᴛᴇʟᴇɢʀᴀᴍ ᴘʀᴏғɪʟᴇ ɪɴᴛᴇʟ & sᴏᴄɪᴀʟ ʜᴀɴᴅʟᴇ ғɪɴᴅᴇʀ</i>\n\n"
        "  • <code>/whois [ᴅᴏᴍᴀɪɴ]</code> • <code>/subdomains [ᴅᴏᴍᴀɪɴ]</code>\n"
        "    ╰ <i>ᴅᴏᴍᴀɪɴ ʀᴇɢɪsᴛʀᴀʀ & ᴘᴜʙʟɪᴄ sᴜʙᴅᴏᴍᴀɪɴ sᴄᴀɴɴᴇʀ</i>\n\n"
        "  • <code>/ip [ɪᴘ/ʜᴏsᴛ]</code> • <code>/numinfo [+91xxxx]</code>\n"
        "    ╰ <i>ɢᴇᴏ-ɪᴘ ɪsᴘ ᴛʀᴀᴄᴇʀ & ᴛᴇʟᴇᴄᴏᴍ ᴘʀᴇғɪx ᴍᴇᴛᴀᴅᴀᴛᴀ</i>\n\n"

        "☣️ <b>2. ᴡᴇʙ ᴀᴜᴅɪᴛ & ɴᴇᴛᴡᴏʀᴋ ʀᴇᴄᴏɴ :</b>\n\n"
        "  • <code>/portscan [ɪᴘ/ʜᴏsᴛ]</code> • <code>/sechead [ᴜʀʟ]</code>\n"
        "    ╰ <i>ʟɪᴠᴇ ᴛᴄᴘ ᴘᴏʀᴛ sᴄᴀɴɴᴇʀ & sᴇᴄᴜʀɪᴛʏ ɢʀᴀᴅᴇ (ᴀ-ғ)</i>\n\n"
        "  • <code>/tech [ᴜʀʟ]</code> • <code>/robots [ᴜʀʟ]</code> • <code>/ssl [ᴅᴏᴍᴀɪɴ]</code>\n"
        "    ╰ <i>ᴡᴇʙ sᴛᴀᴄᴋ, ʜɪᴅᴅᴇɴ ᴘᴀᴛʜs & ssʟ ᴄᴇʀᴛɪғɪᴄᴀᴛᴇ ᴀᴜᴅɪᴛ</i>\n\n"
        "  • <code>/cve [sᴏғᴛᴡᴀʀᴇ]</code> • <code>/mac [ᴍᴀᴄ]</code> • <code>/cidr [ɪᴘ/24]</code>\n"
        "    ╰ <i>2026 ᴄᴠᴇ ɪɴᴛᴇʟ, ʜᴀʀᴅᴡᴀʀᴇ ᴠᴇɴᴅᴏʀ & sᴜʙɴᴇᴛ ᴄᴀʟᴄ</i>\n\n"

        "🔐 <b>3. ᴄʀʏᴘᴛᴏɢʀᴀᴘʜʏ & ᴏᴡɴᴇʀ ᴄᴏɴᴛʀᴏʟs :</b>\n\n"
        "  • <code>/jwt [ᴛᴏᴋᴇɴ]</code> • <code>/hash [ᴛᴇxᴛ]</code> • <code>/cipher</code>\n"
        "    ╰ <i>ᴊᴡᴛ ᴅᴇᴄᴏᴅᴇʀ, ᴍᴅ5/sʜᴀ256 & ᴄᴀᴇsᴀʀ ᴄɪᴘʜᴇʀ</i>\n\n"
        "  • <code>/b64</code> • <code>/bin</code> • <code>/pass</code> • <code>/sys</code> • <code>/ping</code>\n"
        "    ╰ <i>ᴇɴᴄᴏᴅᴇʀs, sᴛʀᴏɴɢ ᴘᴀssᴡᴏʀᴅ & sᴇʀᴠᴇʀ ᴛᴇʟᴇᴍᴇᴛʀʏ</i>\n\n"
        "  • <code>/spam</code> • <code>/raid on/off</code> • <code>/purge</code> • <code>/banprank</code>\n"
        "    ╰ <i>ᴏᴡɴᴇʀ-ᴏɴʟʏ ʀᴀɪᴅ ʟᴏᴄᴋᴅᴏᴡɴ, ᴘᴜʀɢᴇ & sᴛʀɪᴋᴇ sɪᴍ</i>\n\n"

        "<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
        "👑 <i>ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ᴏs • ᴄʏʙᴇʀ & sᴇᴄᴜʀɪᴛʏ ᴇᴅɪᴛɪᴏɴ</i>"
    )

@Client.on_message(filters.command(["help3", "studyhelp"], prefixes=["/", "!"]) & ~filters.forwarded, group=-12)
async def sep_help3_cmd(client: Client, message: Message):
    from plugins.yuvii_pro_suite import get_help3_kb
    await message.reply_text(get_clean_study_help3(), reply_markup=get_help3_kb(), disable_web_page_preview=True)
    message.stop_propagation()

@Client.on_message(filters.command(["help4", "cyberhelp", "osint"], prefixes=["/", "!"]) & ~filters.forwarded, group=-12)
async def sep_help4_cmd(client: Client, message: Message):
    from plugins.yuvii_pro_suite import get_help4_kb
    await message.reply_text(get_clean_cyber_help4(), reply_markup=get_help4_kb(), disable_web_page_preview=True)
    message.stop_propagation()

@Client.on_callback_query(filters.regex("^(open_help3|open_help3_inline|open_help4_inline)$"), group=-12)
async def sep_help_callbacks(client: Client, cq: CallbackQuery):
    from plugins.yuvii_pro_suite import get_help3_kb, get_help4_kb
    if cq.data == "open_help4_inline":
        await cq.message.edit_text(get_clean_cyber_help4(), reply_markup=get_help4_kb(), disable_web_page_preview=True)
        await cq.answer("🛡️ ʜᴇʟᴘ 4 • ᴄʏʙᴇʀ sᴇᴄᴜʀɪᴛʏ & ᴏsɪɴᴛ")
    else:
        await cq.message.edit_text(get_clean_study_help3(), reply_markup=get_help3_kb(), disable_web_page_preview=True)
        await cq.answer("🎓 ʜᴇʟᴘ 3 • sᴛᴜᴅʏ & ᴇxᴀᴍ sᴜɪᴛᴇ")
