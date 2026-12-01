import os
import re
import glob
from pyrogram import Client, filters
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

ALL_COMMANDS_AZ = [
    ("/8d", "ᴀᴘᴘʟʏ 8ᴅ sᴜʀʀᴏᴜɴᴅ sᴏᴜɴᴅ ᴇғғᴇᴄᴛ ᴏɴ ᴀᴜᴅɪᴏ (ʀᴇᴘʟʏ)"),
    ("/afk", "sᴇᴛ ᴀᴡᴀʏ ғʀᴏᴍ ᴋᴇʏʙᴏᴀʀᴅ sᴛᴀᴛᴜs ᴡɪᴛʜ ᴀᴜᴛᴏ-ʀᴇᴘʟʏ"),
    ("/aiimg", "4-sᴛʏʟᴇ ʜᴅ ᴀɪ ᴀʀᴛ & ɪᴍᴀɢᴇ ɢᴇɴᴇʀᴀᴛᴏʀ"),
    ("/analyze", "ᴅᴇᴇᴘ ᴀʀᴛɪᴄʟᴇ / ᴜʀʟ sᴜᴍᴍᴀʀɪᴢᴇʀ"),
    ("/anime", "ʜᴅ ᴀɴɪᴍᴇ ᴄʜᴀʀᴀᴄᴛᴇʀ ᴀʀᴛᴡᴏʀᴋ ɢᴀʟʟᴇʀʏ"),
    ("/antilink", "ᴀᴜᴛᴏ-ᴅᴇʟᴇᴛᴇ ᴇxᴛᴇʀɴᴀʟ ʟɪɴᴋs ɪɴ ɢʀᴏᴜᴘ (on/off)"),
    ("/arcade", "3ᴅ ɴᴇᴏɴ ᴠɪᴘᴇʀ ʜᴛᴍʟ5 ᴛᴏᴜᴄʜ ɢᴀᴍᴇ ᴀᴘᴘ"),
    ("/avatar", "ᴅᴏᴡɴʟᴏᴀᴅ ғᴜʟʟ ʜᴅ ᴘʀᴏғɪʟᴇ ᴘʜᴏᴛᴏ (ʀᴇᴘʟʏ/@ᴜsᴇʀ)"),
    ("/b64", "ʙᴀsᴇ64 ᴛᴇxᴛ ᴇɴᴄᴏᴅᴇʀ & ᴅᴇᴄᴏᴅᴇʀ (encode/decode)"),
    ("/bal", "ᴄʜᴇᴄᴋ ʀᴏʏᴀʟ ᴠᴀᴜʟᴛ ᴄᴏɪɴs ʙᴀʟᴀɴᴄᴇ"),
    ("/banprank", "ᴏᴡɴᴇʀ-ᴏɴʟʏ ᴛᴇʀᴍɪɴᴀʟ sᴛʀɪᴋᴇ sɪᴍᴜʟᴀᴛɪᴏɴ"),
    ("/bass", "ʀᴇᴀʟ-ᴛɪᴍᴇ ʜᴇᴀᴠʏ ʙᴀss ʙᴏᴏsᴛ ʀᴇᴍɪx (ʀᴇᴘʟʏ ᴀᴜᴅɪᴏ)"),
    ("/bin", "ᴄᴏɴᴠᴇʀᴛ ᴀɴʏ ᴛᴇxᴛ ɪɴᴛᴏ ʙɪɴᴀʀʏ 0101 ᴄᴏᴅᴇ"),
    ("/calc", "ғᴀsᴛ ᴍᴀᴛʜ ᴇxᴘʀᴇssɪᴏɴ ᴄᴀʟᴄᴜʟᴀᴛᴏʀ"),
    ("/chipmunk", "ʜɪɢʜ-ᴘɪᴛᴄʜ ғᴜɴɴʏ ᴠᴏɪᴄᴇ ᴄʜᴀɴɢᴇʀ (ʀᴇᴘʟʏ ᴠᴏɪᴄᴇ)"),
    ("/cidr", "ɪᴘᴠ4 sᴜʙɴᴇᴛ, ɴᴇᴛᴡᴏʀᴋ & ʜᴏsᴛ ʀᴀɴɢᴇ ᴄᴀʟᴄᴜʟᴀᴛᴏʀ"),
    ("/cipher", "ᴄᴀᴇsᴀʀ ᴄʀʏᴘᴛᴏɢʀᴀᴘʜʏ ᴇɴᴄʀʏᴘᴛᴏʀ & ᴅᴇᴄʀʏᴘᴛᴏʀ"),
    ("/clearnote", "ᴅᴇʟᴇᴛᴇ ᴀ sᴀᴠᴇᴅ ɢʀᴏᴜᴘ ɴᴏᴛᴇ (ᴀᴅᴍɪɴ)"),
    ("/code", "ɪɴsᴛᴀɴᴛ ᴘʏᴛʜᴏɴ, ʙᴏᴛ & ᴡᴇʙ ᴄᴏᴅᴇ ᴀʀᴄʜɪᴛᴇᴄᴛ"),
    ("/cquiz", "ʟɪᴠᴇ ɪɴᴛᴇʀᴀᴄᴛɪᴠᴇ sᴛᴜᴅʏ ǫᴜɪᴢ ᴘᴏʟʟs (1–50)"),
    ("/crypto", "ʟɪᴠᴇ ɪɴʀ (₹) & ᴜsᴅ ($) ᴄʀʏᴘᴛᴏ ᴘʀɪᴄᴇ ᴛʀᴀᴄᴋᴇʀ"),
    ("/cve", "ʟɪᴠᴇ 2026 ᴠᴜʟɴᴇʀᴀʙɪʟɪᴛʏ & ᴄᴠᴇ ɪɴᴛᴇʟʟɪɢᴇɴᴄᴇ"),
    ("/daily", "ᴄʟᴀɪᴍ ᴅᴀɪʟʏ ʀᴏʏᴀʟ ᴄᴏɪɴs ʀᴇᴡᴀʀᴅ"),
    ("/dare", "ɢʀᴏᴜᴘ ᴍᴀsᴛɪ ᴅᴀʀᴇ ᴄʜᴀʟʟᴇɴɢᴇ"),
    ("/define", "ᴇɴɢʟɪsʜ + ʜɪɴᴅɪ ᴡᴏʀᴅ ᴍᴇᴀɴɪɴɢ, sʏɴᴏɴʏᴍs & ᴛʀɪᴄᴋ"),
    ("/diff", "ᴅɪғғᴇʀᴇɴᴄᴇ ʙᴇᴛᴡᴇᴇɴ ᴛᴡᴏ ᴛᴏᴘɪᴄs (ᴀ vs ʙ)"),
    ("/dns", "ᴅᴏᴍᴀɪɴ ᴛᴏ ɪᴘ ᴀᴅᴅʀᴇss ᴅɴs ʀᴇsᴏʟᴠᴇʀ"),
    ("/duel", "1ᴠ1 ᴄᴏɪɴ ʙᴀᴛᴛʟᴇ ᴄʜᴀʟʟᴇɴɢᴇ (ʀᴇᴘʟʏ ᴛᴏ ғʀɪᴇɴᴅ)"),
    ("/essay", "ᴇxᴀᴍ-ʀᴇᴀᴅʏ ᴇssᴀʏ & ᴘᴀʀᴀɢʀᴀᴘʜ ᴡʀɪᴛᴇʀ"),
    ("/filter", "sᴇᴛ ᴋᴇʏᴡᴏʀᴅ ᴀᴜᴛᴏ-ʀᴇᴘʟʏ ɪɴ ɢʀᴏᴜᴘ (ᴀᴅᴍɪɴ)"),
    ("/flash", "sᴘᴏɪʟᴇʀ ʀᴇᴠɪsɪᴏɴ ғʟᴀsʜᴄᴀʀᴅs ғᴏʀ ᴍᴇᴍᴏʀʏ"),
    ("/font", "ʀᴏʏᴀʟ ᴜɴɪᴄᴏᴅᴇ sᴛʏʟɪsʜ ɴᴀᴍᴇ ɢᴇɴᴇʀᴀᴛᴏʀ"),
    ("/formula", "ᴄʜᴀᴘᴛᴇʀ-ᴡɪsᴇ ᴍᴀᴛʜ / sᴄɪᴇɴᴄᴇ ғᴏʀᴍᴜʟᴀ sʜᴇᴇᴛ"),
    ("/giveaway", "ʟɪᴠᴇ ɢʀᴏᴜᴘ ɢɪᴠᴇᴀᴡᴀʏ & ᴀᴜᴛᴏ-ᴡɪɴɴᴇʀ ᴘɪᴄᴋᴇʀ"),
    ("/gk", "ᴛᴏᴘ 15 ᴇxᴀᴍ-ᴏʀɪᴇɴᴛᴇᴅ ɢᴋ & ɢs ᴏɴᴇ-ʟɪɴᴇʀs"),
    ("/hack", "ʟɪᴠᴇ ᴀɴɪᴍᴀᴛᴇᴅ ʜᴀᴄᴋᴇʀ ᴛᴇʀᴍɪɴᴀʟ ᴘʀᴀɴᴋ (ʀᴇᴘʟʏ)"),
    ("/hash", "ᴍᴅ5 & sʜᴀ-256 ᴄʀʏᴘᴛᴏɢʀᴀᴘʜɪᴄ ʜᴀsʜ ɢᴇɴᴇʀᴀᴛᴏʀ"),
    ("/headers", "ɪɴsᴘᴇᴄᴛ ʀᴀᴡ ʜᴛᴛᴘ ʀᴇsᴘᴏɴsᴇ ʜᴇᴀᴅᴇʀs ᴏғ ᴜʀʟ"),
    ("/help", "ᴏᴘᴇɴ ᴍᴀɪɴ ᴍᴜsɪᴄ & ɢᴜᴀʀᴅ ʜᴇʟᴘ ᴍᴇɴᴜ"),
    ("/help2", "ᴏᴘᴇɴ ᴜʟᴛʀᴀ 15 ᴠɪᴘ ғᴇᴀᴛᴜʀᴇs ᴍᴇɴᴜ"),
    ("/help3", "ᴏᴘᴇɴ sᴛᴜᴅʏ, ǫᴜɪᴢ & ᴇxᴀᴍ sᴜɪᴛᴇ ᴍᴇɴᴜ"),
    ("/help4", "ᴏᴘᴇɴ ᴄʏʙᴇʀ sᴇᴄᴜʀɪᴛʏ, ᴏsɪɴᴛ & ᴏᴡɴᴇʀ ᴍᴇɴᴜ"),
    ("/help5", "ᴏᴘᴇɴ ɴᴇxᴛ-ɢᴇɴ ᴀɪ, ɢᴀᴍᴇs & sᴛᴜᴅɪᴏ ᴍᴇɴᴜ"),
    ("/imagine", "ɢᴇɴᴇʀᴀᴛᴇ ʜᴅ ᴀɪ ɪᴍᴀɢᴇ ғʀᴏᴍ ᴛᴇxᴛ ᴘʀᴏᴍᴘᴛ"),
    ("/imgsolve", "sᴏʟᴠᴇ ǫᴜᴇsᴛɪᴏɴ ᴘʜᴏᴛᴏ sᴛᴇᴘ-ʙʏ-sᴛᴇᴘ (ʀᴇᴘʟʏ ᴘʜᴏᴛᴏ)"),
    ("/ip", "ʟɪᴠᴇ ɢᴇᴏ-ɪᴘ ʟᴏᴄᴀᴛɪᴏɴ, ɪsᴘ & ᴀsɴ ʟᴏᴏᴋᴜᴘ"),
    ("/jail", "ᴘᴜᴛ ᴀɴʏ ᴜsᴇʀ ʙᴇʜɪɴᴅ ᴊᴀɪʟ ʙᴀʀs ᴘᴏsᴛᴇʀ (ʀᴇᴘʟʏ)"),
    ("/json", "ɪɴsᴘᴇᴄᴛ ʀᴀᴡ ᴍᴇssᴀɢᴇ & ᴜsᴇʀ ɪᴅs (ʀᴇᴘʟʏ)"),
    ("/jwt", "ᴅᴇᴄᴏᴅᴇ ᴊᴡᴛ sᴇᴄᴜʀɪᴛʏ ᴛᴏᴋᴇɴ ʜᴇᴀᴅᴇʀ & ᴘᴀʏʟᴏᴀᴅ"),
    ("/lyrics", "ғɪɴᴅ ғᴜʟʟ sᴏɴɢ ʟʏʀɪᴄs & sɪɴɢᴇʀ ɪɴғᴏ"),
    ("/mac", "ʟᴏᴏᴋᴜᴘ ʜᴀʀᴅᴡᴀʀᴇ ᴠᴇɴᴅᴏʀ ғʀᴏᴍ ᴍᴀᴄ ᴀᴅᴅʀᴇss"),
    ("/mafia", "ᴍᴜʟᴛɪᴘʟᴀʏᴇʀ ᴍᴀғɪᴀ / ɪᴍᴘᴏsᴛᴏʀ ɢᴀᴍᴇ ɪɴ ɢʀᴏᴜᴘ"),
    ("/meme", "ᴄʀᴇᴀᴛᴇ ʜᴅ ᴍᴇᴍᴇ ᴏɴ ᴘʜᴏᴛᴏ (Top | Bottom)"),
    ("/mines", "5x5 sᴛᴀᴋᴇ-sᴛʏʟᴇ ᴅɪᴀᴍᴏɴᴅ ᴍɪɴᴇs ʙᴜᴛᴛᴏɴ ɢᴀᴍᴇ"),
    ("/movie", "ɪᴍᴅʙ ʀᴀᴛɪɴɢ, ᴄᴀsᴛ, ᴏᴛᴛ & sᴛᴏʀʏ ᴏғ ᴍᴏᴠɪᴇ"),
    ("/news", "ʟɪᴠᴇ 2026 ᴛᴏᴘ ʜᴇᴀᴅʟɪɴᴇs & ᴄᴜʀʀᴇɴᴛ ᴀғғᴀɪʀs"),
    ("/notes", "ᴄᴏɴᴄɪsᴇ ᴇxᴀᴍ-ᴏʀɪᴇɴᴛᴇᴅ ʜᴀɴᴅᴡʀɪᴛᴛᴇɴ-sᴛʏʟᴇ ɴᴏᴛᴇs"),
    ("/numinfo", "ᴛᴇʟᴇᴄᴏᴍ ʀᴇɢɪᴏɴ & ɴᴜᴍʙᴇʀ ᴘʀᴇғɪx ᴍᴇᴛᴀᴅᴀᴛᴀ"),
    ("/ocr", "ᴇxᴛʀᴀᴄᴛ ᴛᴇxᴛ ғʀᴏᴍ ᴀɴʏ ᴘʜᴏᴛᴏ / ɴᴏᴛᴇs (ʀᴇᴘʟʏ)"),
    ("/pass", "ɢᴇɴᴇʀᴀᴛᴇ ʙᴀɴᴋ-ɢʀᴀᴅᴇ sᴛʀᴏɴɢ ᴘᴀssᴡᴏʀᴅ"),
    ("/pdf", "ᴄᴏɴᴠᴇʀᴛ ɴᴏᴛᴇs ᴛᴇxᴛ ɪɴᴛᴏ sᴛᴜᴅʏ ᴘᴅғ (ʀᴇᴘʟʏ)"),
    ("/ping", "ᴄʜᴇᴄᴋ ʀᴇᴀʟ-ᴛɪᴍᴇ ʙᴏᴛ ʀᴇsᴘᴏɴsᴇ sᴘᴇᴇᴅ (ms)"),
    ("/play", "ᴘʟᴀʏ ᴀᴜᴅɪᴏ / ᴍᴜsɪᴄ ɪɴ ɢʀᴏᴜᴘ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ"),
    ("/podcast", "ɢᴇɴᴇʀᴀᴛᴇ ʜɪɴɢʟɪsʜ ᴀᴜᴅɪᴏ ʀᴇᴠɪsɪᴏɴ ᴘᴏᴅᴄᴀsᴛ"),
    ("/poll", "ᴄʀᴇᴀᴛᴇ ɪɴsᴛᴀɴᴛ ɢʀᴏᴜᴘ ᴠᴏᴛɪɴɢ ᴘᴏʟʟ"),
    ("/portscan", "ʟɪᴠᴇ ᴛᴄᴘ ᴏᴘᴇɴ ᴘᴏʀᴛ & sᴇʀᴠɪᴄᴇ sᴄᴀɴɴᴇʀ"),
    ("/profile", "ɢᴇɴᴇʀᴀᴛᴇ ʜᴅ ᴄʏʙᴇʀ ɪᴅᴇɴᴛɪᴛʏ & ʀᴀɴᴋ ᴄᴀʀᴅ"),
    ("/purge", "ᴏᴡɴᴇʀ-ᴏɴʟʏ ʙᴜʟᴋ ᴍᴇssᴀɢᴇ ᴄʟᴇᴀɴᴇʀ (ʀᴇᴘʟʏ)"),
    ("/pyq", "ᴘʀᴇᴠɪᴏᴜs ʏᴇᴀʀ ǫᴜᴇsᴛɪᴏɴs ᴡɪᴛʜ ᴀɴsᴡᴇʀs"),
    ("/q", "ᴄᴏɴᴠᴇʀᴛ ᴀɴʏ ᴍᴇssᴀɢᴇ ɪɴᴛᴏ ǫᴜᴏᴛʟʏ sᴛɪᴄᴋᴇʀ (ʀᴇᴘʟʏ)"),
    ("/qr", "ɢᴇɴᴇʀᴀᴛᴇ ʜᴅ ǫʀ ᴄᴏᴅᴇ ғʀᴏᴍ ᴛᴇxᴛ / ʟɪɴᴋ"),
    ("/raid", "ᴏᴡɴᴇʀ-ᴏɴʟʏ ɢʀᴏᴜᴘ ʟᴏᴄᴋᴅᴏᴡɴ sʜɪᴇʟᴅ (on/off)"),
    ("/rich", "ᴛᴏᴘ 10 ʀɪᴄʜᴇsᴛ ᴄᴏɪɴ ᴘʟᴀʏᴇʀs ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ"),
    ("/roast", "ғᴜɴɴʏ ʜɪɴɢʟɪsʜ ʀᴏᴀsᴛ (ʀᴇᴘʟʏ ᴛᴏ ғʀɪᴇɴᴅ)"),
    ("/rob", "sᴛᴇᴀʟ ᴄᴏɪɴs ғʀᴏᴍ ᴀɴᴏᴛʜᴇʀ ᴘʟᴀʏᴇʀ's ᴠᴀᴜʟᴛ (ʀᴇᴘʟʏ)"),
    ("/robot", "sᴄɪ-ғɪ ʀᴏʙᴏᴛ ᴠᴏɪᴄᴇ ᴄʜᴀɴɢᴇʀ (ʀᴇᴘʟʏ ᴠᴏɪᴄᴇ)"),
    ("/robots", "sᴄᴀɴ ᴡᴇʙsɪᴛᴇ robots.txt & ʜɪᴅᴅᴇɴ ᴘᴀᴛʜs"),
    ("/save", "sᴀᴠᴇ ʀᴏsᴇ-sᴛʏʟᴇ ɢʀᴏᴜᴘ ɴᴏᴛᴇ (#name)"),
    ("/saved", "ʟɪsᴛ ᴀʟʟ sᴀᴠᴇᴅ ɴᴏᴛᴇs ɪɴ ɢʀᴏᴜᴘ"),
    ("/sechead", "ᴡᴇʙsɪᴛᴇ sᴇᴄᴜʀɪᴛʏ ʜᴇᴀᴅᴇʀ ᴀᴜᴅɪᴛ & ɢʀᴀᴅᴇ (ᴀ–ғ)"),
    ("/ship", "ᴠɪsᴜᴀʟ ʟᴏᴠᴇ / ғʀɪᴇɴᴅsʜɪᴘ ᴍᴇᴛᴇʀ ᴄᴀʀᴅ (ʀᴇᴘʟʏ)"),
    ("/short", "ɪɴsᴛᴀɴᴛ ᴜʀʟ sʜᴏʀᴛᴇɴᴇʀ (tinyurl)"),
    ("/slowed", "sʟᴏᴡᴇᴅ + ʀᴇᴠᴇʀʙ ʟᴏ-ғɪ ᴀᴜᴅɪᴏ ʀᴇᴍɪx (ʀᴇᴘʟʏ)"),
    ("/social", "ᴄʀᴏss-ᴘʟᴀᴛғᴏʀᴍ sᴏᴄɪᴀʟ ᴜsᴇʀɴᴀᴍᴇ ғɪɴᴅᴇʀ"),
    ("/solve", "sᴛᴇᴘ-ʙʏ-sᴛᴇᴘ ᴍᴀᴛʜ & sᴄɪᴇɴᴄᴇ ᴅᴏᴜʙᴛ sᴏʟᴠᴇʀ"),
    ("/spam", "ᴏᴡɴᴇʀ-ᴏɴʟʏ ᴍᴇssᴀɢᴇ ʀᴇᴘᴇᴀᴛᴇʀ (1–30)"),
    ("/ssl", "ᴡᴇʙsɪᴛᴇ ssʟ ᴄᴇʀᴛɪғɪᴄᴀᴛᴇ & ᴇxᴘɪʀʏ ɪɴsᴘᴇᴄᴛᴏʀ"),
    ("/start", "ᴏᴘᴇɴ ʀᴏʏᴀʟ ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ʜᴏᴍᴇ ᴅᴀsʜʙᴏᴀʀᴅ"),
    ("/sticker", "ᴄᴏɴᴠᴇʀᴛ ᴀɴʏ ᴘʜᴏᴛᴏ ɪɴᴛᴏ ᴛᴇʟᴇɢʀᴀᴍ sᴛɪᴄᴋᴇʀ"),
    ("/subdomains", "ᴘᴜʙʟɪᴄ ᴄᴇʀᴛɪғɪᴄᴀᴛᴇ sᴜʙᴅᴏᴍᴀɪɴ sᴄᴀɴɴᴇʀ"),
    ("/sys", "ʟɪᴠᴇ ᴜʙᴜɴᴛᴜ / ʟɪɴᴜx ᴏs, ᴅɪsᴋ & ᴜᴘᴛɪᴍᴇ sᴛᴀᴛs"),
    ("/tagall", "ᴀᴅᴍɪɴ-ᴏɴʟʏ ᴍᴇɴᴛɪᴏɴ ᴀʟʟ ɢʀᴏᴜᴘ ᴍᴇᴍʙᴇʀs"),
    ("/tech", "ᴅᴇᴛᴇᴄᴛ ᴡᴇʙsɪᴛᴇ ᴛᴇᴄʜ sᴛᴀᴄᴋ, ᴄᴍs & ᴄᴅɴ"),
    ("/tginfo", "ᴅᴇᴇᴘ ᴛᴇʟᴇɢʀᴀᴍ ᴘʀᴏғɪʟᴇ, ʙɪᴏ & ᴅᴄ ɪɴᴛᴇʟ"),
    ("/tgm", "ᴜᴘʟᴏᴀᴅ ᴘʜᴏᴛᴏ ᴛᴏ ᴘᴇʀᴍᴀɴᴇɴᴛ ᴡᴇʙ ᴜʀʟ (ʀᴇᴘʟʏ)"),
    ("/timer", "sᴇᴛ ᴘᴏᴍᴏᴅᴏʀᴏ sᴛᴜᴅʏ / ғᴏᴄᴜs ᴛɪᴍᴇʀ"),
    ("/tr", "ᴛʀᴀɴsʟᴀᴛᴇ ᴀɴʏ ᴛᴇxᴛ ᴛᴏ ʜɪɴᴅɪ / ᴇɴɢʟɪsʜ"),
    ("/trivia", "ғᴀsᴛᴇsᴛ-ғɪɴɢᴇʀ ᴋʙᴄ ʙᴜᴛᴛᴏɴ ǫᴜɪᴢ"),
    ("/truth", "ɢʀᴏᴜᴘ ᴍᴀsᴛɪ ᴛʀᴜᴛʜ ǫᴜᴇsᴛɪᴏɴ"),
    ("/tts", "ᴛᴇxᴛ ᴛᴏ ʜɪɴᴅɪ ᴀɪ ᴠᴏɪᴄᴇ ɴᴏᴛᴇ"),
    ("/tts_en", "ᴛᴇxᴛ ᴛᴏ ᴇɴɢʟɪsʜ ᴀɪ ᴠᴏɪᴄᴇ ɴᴏᴛᴇ"),
    ("/ttt", "ʟɪᴠᴇ 2-ᴘʟᴀʏᴇʀ ᴛɪᴄ-ᴛᴀᴄ-ᴛᴏᴇ ʙᴜᴛᴛᴏɴ ɢᴀᴍᴇ"),
    ("/uinfo", "ɪɴsᴘᴇᴄᴛ ᴜsᴇʀ ɪᴅ, ᴅᴄ & ʀᴏʟᴇ (ʀᴇᴘʟʏ/@ᴜsᴇʀ)"),
    ("/vocab", "ᴅᴀɪʟʏ 5 s sᴄ / ᴇxᴀᴍ ᴠᴏᴄᴀʙᴜʟᴀʀʏ + ᴍᴇᴍᴏʀʏ ᴛʀɪᴄᴋ"),
    ("/vnote", "ᴄᴏɴᴠᴇʀᴛ ᴠɪᴅᴇᴏ ɪɴᴛᴏ ʀᴏᴜɴᴅ ᴄɪʀᴄʟᴇ ᴠɪᴅᴇᴏ ɴᴏᴛᴇ"),
    ("/vplay", "ᴘʟᴀʏ ᴠɪᴅᴇᴏ ɪɴ ɢʀᴏᴜᴘ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ"),
    ("/wanted", "ɢᴇɴᴇʀᴀᴛᴇ ᴡᴀɴᴛᴇᴅ ʙᴏᴜɴᴛʏ ᴘᴏsᴛᴇʀ (ʀᴇᴘʟʏ)"),
    ("/weather", "ʟɪᴠᴇ ᴄɪᴛʏ ᴡᴇᴀᴛʜᴇʀ & ᴛᴇᴍᴘᴇʀᴀᴛᴜʀᴇ"),
    ("/webgen", "ʙᴜɪʟᴅ ʟɪᴠᴇ ʜᴛᴍʟ5 ᴡᴇʙ ᴀᴘᴘ / ɢᴀᴍᴇ ғɪʟᴇ"),
    ("/welcome", "ᴛᴏɢɢʟᴇ ʀᴏʏᴀʟ ᴡᴇʟᴄᴏᴍᴇ ᴄᴀʀᴅ ɪɴ ɢʀᴏᴜᴘ (on/off)"),
    ("/whisper", "sᴇɴᴅ sᴇᴄʀᴇᴛ ɢʀᴏᴜᴘ ᴍᴇssᴀɢᴇ ᴛᴏ 1 ᴜsᴇʀ"),
    ("/whois", "ᴏғғɪᴄɪᴀʟ ᴅᴏᴍᴀɪɴ ʀᴇɢɪsᴛʀᴀʀ & ᴇxᴘɪʀʏ ʟᴏᴏᴋᴜᴘ"),
    ("/wordle", "ʟɪᴠᴇ 5-ʟᴇᴛᴛᴇʀ ɢʀᴏᴜᴘ ᴡᴏʀᴅʟᴇ ɢᴀᴍᴇ"),
    ("/ytdl", "ᴅɪʀᴇᴄᴛ ɪɴʟɪɴᴇ ᴍᴘ3 & 720ᴘ ᴍᴘ4 ᴅᴏᴡɴʟᴏᴀᴅᴇʀ"),
    ("/ytsum", "ʏᴏᴜᴛᴜʙᴇ ʟᴇᴄᴛᴜʀᴇ / ᴠɪᴅᴇᴏ ɴᴏᴛᴇs & sᴜᴍᴍᴀʀʏ")
]

def build_allcmd_page(page: int = 1):
    total = len(ALL_COMMANDS_AZ)
    mid = (total + 1) // 2
    chunk = ALL_COMMANDS_AZ[:mid] if page == 1 else ALL_COMMANDS_AZ[mid:]
    span = "ᴀ — ᴍ" if page == 1 else "ɴ — ᴢ"

    lines = [
        f"📜 <b>「 ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ • ᴀ ᴛᴏ ᴢ ᴄᴏᴍᴍᴀɴᴅs ({span}) 」</b> 👑",
        f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>",
        f"📊 <b>ᴛᴏᴛᴀʟ ᴀᴄᴛɪᴠᴇ ᴄᴏᴍᴍᴀɴᴅs :</b> <code>{total}</code>  |  <b>ᴘᴀɢᴇ :</b> <code>{page}/2</code>\n"
    ]
    for cmd, desc in chunk:
        lines.append(f"• <code>{cmd}</code> — <i>{desc}</i>")

    lines.append("\n<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>")
    lines.append("👑 <i>ʏᴜᴠɪɪ ᴛʜᴀᴋᴜʀ ᴏs • ᴄᴏᴍᴘʟᴇᴛᴇ ɪɴᴅᴇx</i>")

    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("⬅️ ᴘᴀɢᴇ 1 (ᴀ–ᴍ)", callback_data="allcmd_p:1"),
            InlineKeyboardButton("➡️ ᴘᴀɢᴇ 2 (ɴ–ᴢ)", callback_data="allcmd_p:2")
        ],
        [
            InlineKeyboardButton("🔍 ʟɪᴠᴇ sᴄᴀɴ ᴀʟʟ ғɪʟᴇs", callback_data="allcmd_scan"),
            InlineKeyboardButton("🗑️ ᴄʟᴏsᴇ", callback_data="close_help3")
        ]
    ])
    return "\n".join(lines), kb

@Client.on_message(filters.command(["allcmd", "cmds", "commands", "az"], prefixes=["/", "!"]) & ~filters.forwarded, group=-12)
async def allcmd_handler(client: Client, message: Message):
    txt, kb = build_allcmd_page(1)
    await message.reply_text(txt, reply_markup=kb, disable_web_page_preview=True)
    message.stop_propagation()

@Client.on_callback_query(filters.regex(r"^allcmd_(p:[12]|scan)$"), group=-12)
async def allcmd_callbacks(client: Client, cq: CallbackQuery):
    if cq.data == "allcmd_scan":
        found = set()
        for path in ["main.py"] + glob.glob("plugins/*.py"):
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                for m in re.finditer(r"filters\.command\(\s*(\[[^\]]+\]|[\"\'][^\"\']+[\"\'])", content):
                    raw = m.group(1)
                    for name in re.findall(r"[\"\']([a-zA-Z0-9_]+)[\"\']", raw):
                        if not name.startswith(("old_", "disabled_")):
                            found.add("/" + name.lower())
            except Exception:
                pass
        sorted_cmds = sorted(found)
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴀ–ᴢ ɢᴜɪᴅᴇ", callback_data="allcmd_p:1")]])
        await cq.message.edit_text(
            f"🔍 <b>「 ʟɪᴠᴇ ʀᴇɢɪsᴛᴇʀᴇᴅ ᴄᴏᴍᴍᴀɴᴅs ({len(sorted_cmds)}) 」</b>\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>\n\n"
            f"<code>{'  '.join(sorted_cmds[:140])}</code>\n\n"
            f"<code>━━━━━━━━━━━━━━━━━━━━━━━━━━</code>",
            reply_markup=kb
        )
        await cq.answer(f"✅ {len(sorted_cmds)} Live Commands Found!")
        return

    page = int(cq.data.split(":")[1])
    txt, kb = build_allcmd_page(page)
    try:
        await cq.message.edit_text(txt, reply_markup=kb, disable_web_page_preview=True)
    except Exception:
        pass
    await cq.answer(f"📄 Page {page}")
