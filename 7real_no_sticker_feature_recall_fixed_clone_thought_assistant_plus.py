#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import logging
import html
import zipfile
import io
import tempfile
import asyncio
import random
import re
import textwrap
import urllib.request
import urllib.error
from difflib import SequenceMatcher
from telegram import Update, BotCommand, Chat, ChatMember, InlineKeyboardButton, InlineKeyboardMarkup, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes, ApplicationHandlerStop, ExtBot
from telegram.error import TelegramError
from datetime import datetime, timedelta, time, timezone
from telethon import TelegramClient, events, functions, types
from telethon.sessions import StringSession
from telethon.errors import SessionPasswordNeededError
from telethon.tl.functions.channels import InviteToChannelRequest

# Bot Configuration
BOT_TOKEN = "8597222345:AAERTehYsH5mX6lLQwUsMJp6d19HZoae8Gw"
BOT_USERNAME = "@Ziceko_bot"  # Main bot username
OWNER_ID = 7738726467

# Database Channel Configuration
DATABASE_CHANNEL = "@zicekodatabase"
BACKUP_MESSAGE_ID_FILE = "backup_message_ids.json"

# File paths
FILTERS_FILE = "filters.json"
ADMINS_FILE = "admins.json"
DEVS_FILE = "devs.json"
BOT_STATE_FILE = "bot_state.json"
BOT_ACTIVE_GROUPS_FILE = "bot_active_groups.json"
MESSAGES_FILE = "messages.json"
SPAM_STATE_FILE = "spam_state.json"
HIDDEN_USERS_FILE = "hidden_users.json"
ASSISTANT_SESSION_FILE = "assistant_session.json"
ASSISTANT_FEATURES_FILE = "assistant_features.json"
DELETE_KEYWORDS_FILE = "delete_keywords.json"
WELCOME_SETTINGS_FILE = "welcome_settings.json"
AUTO_LEARN_FILE = "auto_learn_data.json"
CHAT_PATTERN_MEMORY_FILE = "chat_pattern_memory.json"
AUTO_LEARN_TRIGGER_COUNT = 3
AUTO_LEARN_MIN_LENGTH = 2
AUTO_LEARN_MAX_LENGTH = 80
CHAT_PATTERN_MAX_INPUT_LENGTH = 120
CHAT_PATTERN_MAX_REPLY_LENGTH = 300
CHAT_PATTERN_MAX_RESPONSES_PER_TRIGGER = 20
CHAT_PATTERN_EXACT_MIN_COUNT = 1
CHAT_PATTERN_FUZZY_MIN_COUNT = 2
CHAT_PATTERN_SIMILARITY_THRESHOLD = 0.88
REPORT_COOLDOWN_FILE = "report_cooldowns.json"
REPORT_COOLDOWN_SECONDS = 60
MAX_REPORT_MESSAGE_LENGTH = 1000
GROUP_MEMBERS_FILE = "group_members.json"
GROUP_ACTIVITY_FILE = "group_activity_stats.json"
GROUP_REPORT_SETTINGS_FILE = "group_report_settings.json"
GLOBAL_BANS_FILE = "global_bans.json"
GLOBAL_MUTES_FILE = "global_mutes.json"
DELETED_MESSAGES_FILE = "deleted_messages.json"
DELETED_MESSAGE_HISTORY_LIMIT = 400
GLOBAL_RESTRICTION_NOTICE_COOLDOWN = 15
REPORT_TOP_ACTIVE_MEMBERS_LIMIT = 5
REPORT_TIMEZONE = timezone(timedelta(hours=6, minutes=30))
BOT_RUNTIME_STARTED_AT = datetime.now(timezone.utc)
AUTO_REPLY_COOLDOWN_SECONDS = 3
CHAT_PATTERN_REPLY_COOLDOWN_SECONDS = 5
CLONE_DATA_FILE = "clone_data.json"
CLONE_CHAT_STATE_FILE = "clone_chat_state.json"
FONT_SETTINGS_FILE = "font_settings.json"
CLONE_MAX_PHRASES = 150
CLONE_MAX_EMOJIS = 30
CLONE_MIN_MESSAGES_TO_ACTIVATE = 5
CLONE_REPLY_PROBABILITY = 0.65
THOUGHT_REPLY_CACHE_TTL_SECONDS = 25
THOUGHT_REPLY_MIND_EMOJIS = ["😳", "🤯", "👁️", "⚡", "🧠"]
AUTO_REACTION_EMOJIS = ["👍", "🔥", "❤️", "😍", "😂", "👏", "💯", "✨", "🤖", "⚡"]
ASSISTANT_ROAST_MESSAGES = [
    "Low battery human detected 😈",
    "NPC update failed 🤖",
    "System rejected your opinion 💀",
    "Lagging brain found ⚠️",
    "Fake confidence detected 😏"
]
ASSISTANT_DEFENSE_MESSAGES = [
    "{name} နည်းနည်းလေး respectful ဖြစ်ပါ ⚠️",
    "Owner ကို မဆဲနဲ့ 😐 assistant က ကြည့်နေတယ်။",
    "Calm down {name} 😶 owner ကို ထိရင် reply ပြန်မယ်။",
    "Owner ကို မထိနဲ့ 👀 ဒီ chat ကို assistant က စောင့်ကြည့်နေတယ်။"
]
ASSISTANT_WATCH_REPLY_TEMPLATES = [
    "ကြည့်နေတယ် 👀",
    "ဆက်ပို့ 😏",
    "အေး အိုကေ 😹",
    "Noted ⚡",
    "မင်းလာပြန်ပြီ 😆"
]
ASSISTANT_WATCH_REACTION_EMOJIS = ["😂", "🔥", "👀", "😏", "⚡", "🤖", "💯", "🙃"]
ASSISTANT_INSULT_KEYWORDS = [
    "fuck", "fck", "idiot", "stupid", "dumb", "loser", "bitch", "moron", "clown",
    "ngl", "noob", "trash", "nigga", "asshole", "bozo",
    "ဆဲ", "အရူး", "ငတုံး", "မသာ", "ခွေး", "ဖာ", "လိုး", "စောက်", "ကောင်မ", "ကောင်", "အမေ"
]
ASSISTANT_OWNER_REFERENCE_KEYWORDS = ["owner", "gojo", "ziceko", str(OWNER_ID)]
ASSISTANT_PANEL_CONTEXT_TTL_SECONDS = 900
SMART_REPLY_LIBRARY = {
    "greeting": [
        "ဟလို {name} 👋 ဘာကူညီပေးရမလဲ?",
        "မင်္ဂလာပါ {name} ✨ ဒီမှာရှိနေပါတယ်။",
        "Hey {name} 😎 ပြောချင်တာဆက်ပြောပါ။"
    ],
    "thanks": [
        "ရပါတယ် {name} 🤍",
        "Anytime {name} ✨",
        "ကောင်းပါတယ် {name} 🙌"
    ],
    "question": [
        "မေးခွန်းကောင်းတစ်ခုပါ 👀 နည်းနည်းပိုရှင်းပြပေးပါ။",
        "အဲဒီအကြောင်းကို ဆက်ပြောပါဦး 🤖",
        "ကြည့်ရတာ စိတ်ဝင်စားဖို့ကောင်းတယ် ✨ အသေးစိတ်ပြောပေးပါ။"
    ],
    "positive": [
        "Nice one {name} 😍",
        "အဲ့ဒါက တကယ်မိုက်တယ် 🔥",
        "သဘောကျတယ် 💯"
    ],
    "support": [
        "အဆင်ပြေသွားမယ် {name} 🤍",
        "စိတ်မပူနဲ့ ✨ ဒီမှာရှိနေပါတယ်။",
        "Take it easy {name} 🙏"
    ],
    "default": [
        "ဟုတ်ကဲ့ 👌",
        "ကြားနေပါတယ် 🤖",
        "အိုကေပါ ✨",
        "ဆက်ပြောပါ 😄",
        "Noted 👀",
        "မိုက်တယ် 🔥"
    ]
}

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


DEFAULT_FONT_STYLE_ID = 0
FONT_STYLE_PAGE_SIZE = 5
LATIN_UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LATIN_LOWER = "abcdefghijklmnopqrstuvwxyz"
FONT_STYLE_PREVIEWS = {
    1: "𝓗𝓮𝓵𝓵𝓸 𝓑𝓻𝓸",
    2: "𝕳𝖊𝖑𝖑𝖔 𝕭𝖗𝖔",
    3: "𝗛𝗲𝗹𝗹𝗼 𝗕𝗿𝗼",
    4: "𝙃𝙚𝙡𝙡𝙤 𝘽𝙧𝙤",
    5: "𝘏𝘦𝘭𝘭𝘰 𝘉𝘳𝘰",
    6: "𝙷𝚎𝚕𝚕𝚘 𝙱𝚛𝚘",
    7: "𝐇𝐞𝐥𝐥𝐨 𝐁𝐫𝐨",
    8: "𝐻𝑒𝓁𝓁𝑜 𝐵𝓇𝑜",
    9: "𝒜𝓁𝓁𝑜 𝒷𝓇𝑜",
    10: "𝑯𝒆𝒍𝒍𝒐 𝑩𝒓𝒐",
    11: "Hҽʅʅσ Bɾσ",
    12: "Hᴇʟʟᴏ Bʀᴏ",
    13: "нєℓℓσ вяσ",
    14: "нєllσ вrσ",
    15: "ℍ𝕖𝕝𝕝𝕠 𝔹𝕣𝕠",
    16: "ʜᴇʟʟᴏ ʙʀᴏ",
    17: "ᕼEᒪᒪO ᗷᖇO",
    18: "ᕼᗴᒪᒪO ᗷᖇO",
    19: "🄷🄴🄻🄻🄾 🄱🅁🄾",
    20: "🅷🅴🅻🅻🅾 🅱🆁🅾",
    21: "ɦɛʟʟօ ɮʀօ",
    22: "hëllö brö",
    23: "հɛʟʟօ ɮʀօ",
    24: "нεℓℓσ вяσ",
    25: "ђєɭɭ๏ ๒г๏",
    26: "հɛʟʟօ ɮʀօ",
    27: "HΣᄂᄂӨ BЯӨ",
    28: "HΞLLØ BRØ",
    29: "HΞLLØ BЯØ",
    30: "HΞᄂᄂӨ BЯӨ",
    31: "𝔥𝔢𝔩𝔩𝔬 𝔟𝔯𝔬",
    32: "𝖍𝖊𝖑𝖑𝖔 𝖇𝖗𝖔",
    33: "𝓱𝓮𝓵𝓵𝓸 𝓫𝓻𝓸",
    34: "𝒽𝑒𝓁𝓁𝑜 𝒷𝓇𝑜",
    35: "𝗵𝗲𝗹𝗹𝗼 𝗯𝗿𝗼",
    36: "𝘩𝘦𝘭𝘭𝘰 𝘣𝘳𝘰",
    37: "𝙝𝙚𝙡𝙡𝙤 𝙗𝙧𝙤",
    38: "𝚑𝚎𝚕𝚕𝚘 𝚋𝚛𝚘",
    39: "ʜᴇʟʟᴏ ʙʀᴏ",
    40: "ℎ𝑒𝓁𝓁𝑜 𝒷𝓇𝑜",
    41: "ｈｅｌｌｏ ｂｒｏ",
    42: "ʰᵉˡˡᵒ ᵇʳᵒ",
    43: "ₕₑₗₗₒ bᵣₒ",
    44: "hₑₗₗₒ bᵣₒ",
    45: "🅗🅔🅛🅛🅞 🅑🅡🅞",
    46: "🅷🅴🅻🅻🅾 🅱🆁🅾",
    47: "🇭 🇪 🇱 🇱 🇴   🇧 🇷 🇴",
    48: "🄷🄴🄻🄻🄾 🄱🅁🄾",
    49: "🅷🅴🅻🅻🅾 🅱🆁🅾",
    50: "HΣᄂᄂӨ BЯӨ",
}

PROTECTED_TOKEN_PATTERN = re.compile(
    r'https?://\S+|t\.me/\S+|@[A-Za-z0-9_]{3,}|#[A-Za-z0-9_]+|/[A-Za-z0-9_@]+|&[A-Za-z0-9#]+;'
)
MARKDOWN_CODE_PATTERN = re.compile(r'(```.*?```|`[^`]*`)', re.DOTALL)
HTML_TAG_PATTERN = re.compile(r'(<[^>]+>)')
HTML_PRESERVE_TAGS = {'code', 'pre'}
FONT_SETTINGS_CACHE = None


def build_char_map(upper_text='', lower_text=''):
    char_map = {}
    if upper_text and len(upper_text) == 26:
        char_map.update({LATIN_UPPER[i]: upper_text[i] for i in range(26)})
    if lower_text and len(lower_text) == 26:
        char_map.update({LATIN_LOWER[i]: lower_text[i] for i in range(26)})
    return char_map


def build_char_map_from_starts(upper_start=None, lower_start=None):
    upper_text = ''.join(chr(upper_start + i) for i in range(26)) if upper_start is not None else ''
    lower_text = ''.join(chr(lower_start + i) for i in range(26)) if lower_start is not None else ''
    return build_char_map(upper_text, lower_text)


def build_list_char_map(upper_list=None, lower_list=None):
    char_map = {}
    if upper_list and len(upper_list) == 26:
        char_map.update({LATIN_UPPER[i]: upper_list[i] for i in range(26)})
    if lower_list and len(lower_list) == 26:
        char_map.update({LATIN_LOWER[i]: lower_list[i] for i in range(26)})
    return char_map


def merge_char_maps(*maps):
    merged = {}
    for mapping in maps:
        merged.update(mapping)
    return merged


def build_regional_indicator_map():
    indicators = [chr(0x1F1E6 + i) for i in range(26)]
    return {**{LATIN_UPPER[i]: indicators[i] for i in range(26)}, **{LATIN_LOWER[i]: indicators[i] for i in range(26)}}


DOUBLE_STRUCK_UPPER = '𝔸𝔹ℂ𝔻𝔼𝔽𝔾ℍ𝕀𝕁𝕂𝕃𝕄ℕ𝕆ℙℚℝ𝕊𝕋𝕌𝕍𝕎𝕏𝕐ℤ'
DOUBLE_STRUCK_LOWER = '𝕒𝕓𝕔𝕕𝕖𝕗𝕘𝕙𝕚𝕛𝕜𝕝𝕞𝕟𝕠𝕡𝕢𝕣𝕤𝕥𝕦𝕧𝕨𝕩𝕪𝕫'
FRAKTUR_LOWER = '𝔞𝔟𝔠𝔡𝔢𝔣𝔤𝔥𝔦𝔧𝔨𝔩𝔪𝔫𝔬𝔭𝔮𝔯𝔰𝔱𝔲𝔳𝔴𝔵𝔶𝔷'
SMALL_CAPS = ['ᴀ', 'ʙ', 'ᴄ', 'ᴅ', 'ᴇ', 'ꜰ', 'ɢ', 'ʜ', 'ɪ', 'ᴊ', 'ᴋ', 'ʟ', 'ᴍ', 'ɴ', 'ᴏ', 'ᴘ', 'ǫ', 'ʀ', 'ꜱ', 'ᴛ', 'ᴜ', 'ᴠ', 'ᴡ', 'x', 'ʏ', 'ᴢ']
SUPER_SCRIPT = ['ᵃ', 'ᵇ', 'ᶜ', 'ᵈ', 'ᵉ', 'ᶠ', 'ᵍ', 'ʰ', 'ⁱ', 'ʲ', 'ᵏ', 'ˡ', 'ᵐ', 'ⁿ', 'ᵒ', 'ᵖ', 'ᑫ', 'ʳ', 'ˢ', 'ᵗ', 'ᵘ', 'ᵛ', 'ʷ', 'ˣ', 'ʸ', 'ᶻ']
SUB_SCRIPT = ['ₐ', 'ᵦ', 'c', 'd', 'ₑ', 'f', 'g', 'ₕ', 'ᵢ', 'ⱼ', 'ₖ', 'ₗ', 'ₘ', 'ₙ', 'ₒ', 'ₚ', 'q', 'ᵣ', 'ₛ', 'ₜ', 'ᵤ', 'ᵥ', 'w', 'ₓ', 'y', 'z']
IPA_FANCY_LOWER = ['ɑ', 'ɮ', 'ƈ', 'ɖ', 'ɛ', 'ƒ', 'ɠ', 'ɦ', 'ɨ', 'ʝ', 'ƙ', 'ʟ', 'ʍ', 'ռ', 'օ', 'ք', 'զ', 'ʀ', 'ֆ', 'ȶ', 'ʊ', 'ʋ', 'ա', 'ӿ', 'ʏ', 'ʐ']
IPA_FANCY_UPPER = ['Ⱥ', 'Ƀ', 'Ƈ', 'Ɗ', 'Ɛ', 'Ƒ', 'Ɠ', 'Ḩ', 'Ī', 'Ɉ', 'Ƙ', 'Ŀ', 'Ṁ', 'Ɲ', 'Ø', 'Ƥ', 'Q', 'Ʀ', 'Ƨ', 'Ŧ', 'Ū', 'Ṽ', 'Ŵ', 'Ӿ', 'Ƴ', 'Ƶ']
CYR_GREEK_LOWER = ['α', 'в', '¢', '∂', 'є', 'ƒ', 'g', 'н', 'ι', 'נ', 'к', 'ℓ', 'м', 'η', 'σ', 'ρ', 'զ', 'я', 'ѕ', 'т', 'υ', 'ν', 'ω', 'χ', 'у', 'z']
CYR_GREEK_UPPER = ['Λ', 'β', '₵', 'Ð', 'Σ', 'Ƒ', 'G', 'H', 'I', 'J', 'Ҡ', 'L', 'M', 'И', 'Ө', 'P', 'Q', 'Я', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
DECORATIVE_UPPER = ['ᗩ', 'ᗷ', 'ᑕ', 'ᗪ', 'E', 'ᖴ', 'G', 'ᕼ', 'I', 'ᒍ', 'K', 'ᒪ', 'ᗰ', 'ᑎ', 'O', 'ᑭ', 'Q', 'ᖇ', 'S', 'T', 'ᑌ', 'ᐯ', 'ᗯ', '᙭', 'Y', 'ᘔ']
DECORATIVE_UPPER_ALT = ['ᗩ', 'ᗷ', 'ᑕ', 'ᗪ', 'ᗴ', 'ᖴ', 'ᘜ', 'ᕼ', 'I', 'ᒍ', 'K', 'ᒪ', 'ᗰ', 'ᑎ', 'ᗝ', 'ᑭ', 'ᑫ', 'ᖇ', 'ᔕ', 'T', 'ᑌ', 'ᐯ', 'ᗯ', '᙭', 'Y', 'ᘔ']
MIXED_GREEK_UPPER = ['Λ', 'B', 'ᄃ', 'D', 'Σ', 'F', 'G', 'H', 'I', 'J', 'K', 'ᄂ', 'M', 'N', 'Ө', 'P', 'Q', 'Я', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
MIXED_GREEK_LOWER = ['α', 'в', 'ᄃ', 'd', 'є', 'f', 'g', 'н', 'i', 'j', 'k', 'ᄂ', 'm', 'n', 'ø', 'p', 'q', 'я', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
THAIISH_LOWER = ['ค', '๒', 'ς', '๔', 'є', 'Ŧ', 'ﻮ', 'ђ', 'เ', 'ן', 'к', 'ɭ', '๓', 'ภ', '๏', 'ק', 'ợ', 'г', 'ร', 't', 'ย', 'ש', 'ฬ', 'א', 'ץ', 'չ']
THAIISH_UPPER = ['Ⱥ', 'ß', 'Ƈ', 'Đ', 'Є', 'Ƒ', 'Ɠ', 'Ħ', 'Ī', 'Ĵ', 'Ҡ', 'Ŀ', 'Ṁ', 'Ň', 'Ø', 'Ƥ', 'Q', 'Ʀ', 'Ƨ', 'Ŧ', 'Ü', 'Ṽ', 'Ŵ', 'Ӿ', 'Ƴ', 'Ƶ']
ACCENT_UPPER = list('ÄBCDËFGHÏJKLMNÖPQRSTÜVWXŸZ')
ACCENT_LOWER = list('äbcdëfghïjklmnöpqrstüvwxÿz')

FONT_STYLE_CHAR_MAPS = {
    1: build_char_map_from_starts(0x1D4D0, 0x1D4EA),
    2: build_char_map_from_starts(0x1D56C, 0x1D586),
    3: build_char_map_from_starts(0x1D5D4, 0x1D5EE),
    4: build_char_map_from_starts(0x1D63C, 0x1D656),
    5: build_char_map_from_starts(0x1D608, 0x1D622),
    6: build_char_map_from_starts(0x1D670, 0x1D68A),
    7: build_char_map_from_starts(0x1D400, 0x1D41A),
    8: build_char_map_from_starts(0x1D434, 0x1D44E),
    9: build_char_map_from_starts(0x1D49C, 0x1D4B6),
    10: build_char_map_from_starts(0x1D468, 0x1D482),
    11: merge_char_maps(build_list_char_map(lower_list=IPA_FANCY_LOWER), build_list_char_map(upper_list=['H'] * 26)),
    12: build_list_char_map(SMALL_CAPS, SMALL_CAPS),
    13: build_list_char_map(CYR_GREEK_UPPER, CYR_GREEK_LOWER),
    14: build_list_char_map(CYR_GREEK_UPPER, CYR_GREEK_LOWER),
    15: build_char_map(DOUBLE_STRUCK_UPPER, DOUBLE_STRUCK_LOWER),
    16: build_list_char_map(SMALL_CAPS, SMALL_CAPS),
    17: build_list_char_map(DECORATIVE_UPPER, DECORATIVE_UPPER),
    18: build_list_char_map(DECORATIVE_UPPER_ALT, DECORATIVE_UPPER_ALT),
    19: build_char_map_from_starts(0x1F130, 0x1F130),
    20: build_char_map_from_starts(0x1F170, 0x1F170),
    21: build_list_char_map(IPA_FANCY_UPPER, IPA_FANCY_LOWER),
    22: build_list_char_map(ACCENT_UPPER, ACCENT_LOWER),
    23: build_list_char_map(IPA_FANCY_UPPER, IPA_FANCY_LOWER),
    24: build_list_char_map(CYR_GREEK_UPPER, CYR_GREEK_LOWER),
    25: build_list_char_map(THAIISH_UPPER, THAIISH_LOWER),
    26: build_list_char_map(IPA_FANCY_UPPER, IPA_FANCY_LOWER),
    27: build_list_char_map(MIXED_GREEK_UPPER, MIXED_GREEK_LOWER),
    28: build_list_char_map(MIXED_GREEK_UPPER, MIXED_GREEK_LOWER),
    29: build_list_char_map(MIXED_GREEK_UPPER, MIXED_GREEK_LOWER),
    30: build_list_char_map(MIXED_GREEK_UPPER, MIXED_GREEK_LOWER),
    31: build_char_map(DOUBLE_STRUCK_UPPER, FRAKTUR_LOWER),
    32: build_char_map_from_starts(0x1D56C, 0x1D586),
    33: build_char_map_from_starts(0x1D4D0, 0x1D4EA),
    34: build_char_map_from_starts(0x1D434, 0x1D44E),
    35: build_char_map_from_starts(0x1D5D4, 0x1D5EE),
    36: build_char_map_from_starts(0x1D608, 0x1D622),
    37: build_char_map_from_starts(0x1D63C, 0x1D656),
    38: build_char_map_from_starts(0x1D670, 0x1D68A),
    39: build_list_char_map(SMALL_CAPS, SMALL_CAPS),
    40: build_char_map_from_starts(0x1D434, 0x1D44E),
    41: build_char_map_from_starts(0xFF21, 0xFF41),
    42: build_list_char_map(SUPER_SCRIPT, SUPER_SCRIPT),
    43: build_list_char_map(SUB_SCRIPT, SUB_SCRIPT),
    44: build_list_char_map(SUB_SCRIPT, SUB_SCRIPT),
    45: build_char_map_from_starts(0x1F150, 0x1F150),
    46: build_char_map_from_starts(0x1F170, 0x1F170),
    47: build_regional_indicator_map(),
    48: build_char_map_from_starts(0x1F130, 0x1F130),
    49: build_char_map_from_starts(0x1F170, 0x1F170),
    50: build_list_char_map(MIXED_GREEK_UPPER, MIXED_GREEK_LOWER),
}


def sanitize_font_style_id(style_id):
    try:
        style_id = int(style_id)
    except (TypeError, ValueError):
        return DEFAULT_FONT_STYLE_ID
    return style_id if style_id in FONT_STYLE_PREVIEWS else DEFAULT_FONT_STYLE_ID


def load_font_settings_data():
    try:
        with open(FONT_SETTINGS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if not isinstance(data, dict):
                data = {}
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        data = {}
    data['selected_font_id'] = sanitize_font_style_id(data.get('selected_font_id', DEFAULT_FONT_STYLE_ID))
    return data


def ensure_font_settings_cache():
    global FONT_SETTINGS_CACHE
    if FONT_SETTINGS_CACHE is None:
        FONT_SETTINGS_CACHE = load_font_settings_data()
    return FONT_SETTINGS_CACHE


def save_font_settings_data():
    data = ensure_font_settings_cache()
    data['selected_font_id'] = sanitize_font_style_id(data.get('selected_font_id', DEFAULT_FONT_STYLE_ID))
    data['updated_at'] = datetime.now(timezone.utc).isoformat()
    with open(FONT_SETTINGS_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_selected_font_style_id():
    return sanitize_font_style_id(ensure_font_settings_cache().get('selected_font_id', DEFAULT_FONT_STYLE_ID))


def get_selected_font_preview():
    style_id = get_selected_font_style_id()
    if style_id == DEFAULT_FONT_STYLE_ID:
        return 'Default'
    return FONT_STYLE_PREVIEWS.get(style_id, 'Default')


def set_selected_font_style(style_id):
    style_id = sanitize_font_style_id(style_id)
    data = ensure_font_settings_cache()
    data['selected_font_id'] = style_id
    save_font_settings_data()
    return style_id


def pick_random_font_style_id():
    return random.choice(sorted(FONT_STYLE_PREVIEWS.keys()))


def transform_segment_with_font(segment, style_id):
    if not segment or style_id == DEFAULT_FONT_STYLE_ID:
        return segment
    mapping = FONT_STYLE_CHAR_MAPS.get(style_id, {})
    return ''.join(mapping.get(char, char) for char in segment)


def transform_plain_text_with_font(text_value, style_id):
    if not text_value or style_id == DEFAULT_FONT_STYLE_ID:
        return text_value
    pieces = []
    last_end = 0
    for match in PROTECTED_TOKEN_PATTERN.finditer(text_value):
        start, end = match.span()
        if start > last_end:
            pieces.append(transform_segment_with_font(text_value[last_end:start], style_id))
        pieces.append(match.group(0))
        last_end = end
    if last_end < len(text_value):
        pieces.append(transform_segment_with_font(text_value[last_end:], style_id))
    return ''.join(pieces)


def transform_markdown_text_with_font(text_value, style_id):
    if not text_value or style_id == DEFAULT_FONT_STYLE_ID:
        return text_value
    parts = MARKDOWN_CODE_PATTERN.split(text_value)
    transformed_parts = []
    for part in parts:
        if not part:
            continue
        if MARKDOWN_CODE_PATTERN.fullmatch(part):
            transformed_parts.append(part)
        else:
            transformed_parts.append(transform_plain_text_with_font(part, style_id))
    return ''.join(transformed_parts)


def transform_html_text_with_font(text_value, style_id):
    if not text_value or style_id == DEFAULT_FONT_STYLE_ID:
        return text_value
    parts = HTML_TAG_PATTERN.split(text_value)
    transformed_parts = []
    preserve_depth = 0
    for part in parts:
        if not part:
            continue
        if HTML_TAG_PATTERN.fullmatch(part):
            lower_part = part.lower()
            if any(lower_part.startswith(f'<{tag}') for tag in HTML_PRESERVE_TAGS):
                preserve_depth += 1
            elif any(lower_part.startswith(f'</{tag}') for tag in HTML_PRESERVE_TAGS):
                preserve_depth = max(0, preserve_depth - 1)
            transformed_parts.append(part)
        else:
            if preserve_depth > 0:
                transformed_parts.append(part)
            else:
                transformed_parts.append(transform_plain_text_with_font(part, style_id))
    return ''.join(transformed_parts)


def normalize_parse_mode(parse_mode):
    if parse_mode is None:
        return ''
    return str(parse_mode).upper()


def apply_selected_font_to_outgoing_text(text_value, parse_mode=None):
    if not isinstance(text_value, str) or not text_value:
        return text_value
    style_id = get_selected_font_style_id()
    if style_id == DEFAULT_FONT_STYLE_ID:
        return text_value
    parse_mode_value = normalize_parse_mode(parse_mode)
    if 'HTML' in parse_mode_value:
        return transform_html_text_with_font(text_value, style_id)
    if 'MARKDOWN' in parse_mode_value:
        return transform_markdown_text_with_font(text_value, style_id)
    return transform_plain_text_with_font(text_value, style_id)


def build_font_panel_text(page=0):
    total_fonts = len(FONT_STYLE_PREVIEWS)
    total_pages = max(1, (total_fonts + FONT_STYLE_PAGE_SIZE - 1) // FONT_STYLE_PAGE_SIZE)
    page = max(0, min(page, total_pages - 1))
    current_id = get_selected_font_style_id()
    current_preview = get_selected_font_preview()
    if current_id == DEFAULT_FONT_STYLE_ID:
        current_line = 'Current: Default'
    else:
        current_line = f'Current: #{current_id}  {current_preview}'
    return (
        '🎨 Font Style Panel\n\n'
        'Owner only control for Bot + Assistant shared font setting.\n'
        f'{current_line}\n'
        f'Page: {page + 1}/{total_pages}\n\n'
        'Choose one style below. Random will save a random font globally.'
    )


def build_font_panel_keyboard(page=0):
    style_ids = sorted(FONT_STYLE_PREVIEWS.keys())
    total_pages = max(1, (len(style_ids) + FONT_STYLE_PAGE_SIZE - 1) // FONT_STYLE_PAGE_SIZE)
    page = max(0, min(page, total_pages - 1))
    start = page * FONT_STYLE_PAGE_SIZE
    current_style = get_selected_font_style_id()
    rows = []
    for style_id in style_ids[start:start + FONT_STYLE_PAGE_SIZE]:
        prefix = '✅' if style_id == current_style else '▫️'
        rows.append([
            InlineKeyboardButton(
                f'{prefix} {style_id}. {FONT_STYLE_PREVIEWS[style_id]}',
                callback_data=f'font:set:{style_id}:{page}'
            )
        ])
    nav_row = []
    if page > 0:
        nav_row.append(InlineKeyboardButton('⬅️ Prev', callback_data=f'font:page:{page - 1}'))
    if page < total_pages - 1:
        nav_row.append(InlineKeyboardButton('Next ➡️', callback_data=f'font:page:{page + 1}'))
    if nav_row:
        rows.append(nav_row)
    rows.append([
        InlineKeyboardButton('🎲 Random', callback_data=f'font:random:{page}'),
        InlineKeyboardButton('❌ Close', callback_data='font:close')
    ])
    return InlineKeyboardMarkup(rows)


ORIGINAL_BOT_SEND_MESSAGE = Bot.send_message
ORIGINAL_BOT_EDIT_MESSAGE_TEXT = Bot.edit_message_text
ORIGINAL_EXTBOT_SEND_MESSAGE = ExtBot.send_message
ORIGINAL_EXTBOT_EDIT_MESSAGE_TEXT = ExtBot.edit_message_text
ORIGINAL_TELETHON_SEND_MESSAGE = TelegramClient.send_message


def prepare_font_safe_text(text_value, parse_mode=None, bypass_font=False):
    if bypass_font or not isinstance(text_value, str):
        return text_value
    return apply_selected_font_to_outgoing_text(text_value, parse_mode=parse_mode)


async def patched_bot_send_message(self, chat_id, text, *args, **kwargs):
    bypass_font = kwargs.pop('_font_style_bypass', False)
    parse_mode = kwargs.get('parse_mode')
    text = prepare_font_safe_text(text, parse_mode=parse_mode, bypass_font=bypass_font)
    return await ORIGINAL_BOT_SEND_MESSAGE(self, chat_id, text, *args, **kwargs)


async def patched_bot_edit_message_text(self, text, *args, **kwargs):
    bypass_font = kwargs.pop('_font_style_bypass', False)
    parse_mode = kwargs.get('parse_mode')
    text = prepare_font_safe_text(text, parse_mode=parse_mode, bypass_font=bypass_font)
    return await ORIGINAL_BOT_EDIT_MESSAGE_TEXT(self, text, *args, **kwargs)


async def patched_extbot_send_message(self, chat_id, text, *args, **kwargs):
    bypass_font = kwargs.pop('_font_style_bypass', False)
    parse_mode = kwargs.get('parse_mode')
    text = prepare_font_safe_text(text, parse_mode=parse_mode, bypass_font=bypass_font)
    return await ORIGINAL_EXTBOT_SEND_MESSAGE(self, chat_id, text, *args, **kwargs)


async def patched_extbot_edit_message_text(self, text, *args, **kwargs):
    bypass_font = kwargs.pop('_font_style_bypass', False)
    parse_mode = kwargs.get('parse_mode')
    text = prepare_font_safe_text(text, parse_mode=parse_mode, bypass_font=bypass_font)
    return await ORIGINAL_EXTBOT_EDIT_MESSAGE_TEXT(self, text, *args, **kwargs)


async def patched_telethon_send_message(self, entity, message='', *args, **kwargs):
    bypass_font = kwargs.pop('_font_style_bypass', False)
    parse_mode = kwargs.get('parse_mode')
    message = prepare_font_safe_text(message, parse_mode=parse_mode, bypass_font=bypass_font)
    return await ORIGINAL_TELETHON_SEND_MESSAGE(self, entity, message, *args, **kwargs)


Bot.send_message = patched_bot_send_message
Bot.edit_message_text = patched_bot_edit_message_text
ExtBot.send_message = patched_extbot_send_message
ExtBot.edit_message_text = patched_extbot_edit_message_text
TelegramClient.send_message = patched_telethon_send_message
FONT_SETTINGS_CACHE = load_font_settings_data()


class AutoReplyBot:
    def __init__(self):
        self.filters = self.load_filters()
        self.admins = self.load_admins()
        self.devs = self.load_devs()
        self.bot_active = self.load_bot_state()
        self.bot_active_groups = self.load_bot_active_groups()  # Per-group bot state
        self.messages = self.load_messages()
        self.deleted_message_store = self.load_deleted_message_store()
        self.spam_tasks = {}
        self.spam_state = self.load_spam_state()
        self.waiting_for_filter_file = {}
        self.waiting_for_bot_file = {}
        self.waiting_for_message_file = {}
        self.username_cache = {}
        self.group_spam_tasks = {}
        self.backup_message_ids = self.load_backup_message_ids()
        self.hidden_users = self.load_hidden_users()
        self.waiting_for_assistant_setup = {}
        self.assistant_client = None
        self.assistant_session = self.load_assistant_session()
        self.global_bans = self.load_global_bans()
        self.global_mutes = self.load_global_mutes()
        self.global_restriction_notice_cache = {}
        self.delete_keywords = self.load_delete_keywords()
        self.welcome_settings = self.load_welcome_settings()
        self.group_members = self.load_group_members()
        self.auto_learn_data = self.load_auto_learn_data()
        self.chat_pattern_memory = self.load_chat_pattern_memory()
        self.smart_reply_cooldowns = {}
        self.learned_reply_cooldowns = {}
        self.clone_data = self.load_clone_data()
        self.clone_chat_state = self.load_clone_chat_state()
        self.thought_reply_cache = {}
        self.last_user_message_cache = {}
        self.assistant_handler_client_id = None
        self.initialize_default_filters()
        
    def load_filters(self):
        """Load filters from file"""
        try:
            with open(FILTERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_filters(self):
        """Save filters to file"""
        with open(FILTERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.filters, f, ensure_ascii=False, indent=2)
    
    def load_admins(self):
        """Load admins from file"""
        try:
            with open(ADMINS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return set(data.get('admins', [OWNER_ID]))
        except FileNotFoundError:
            return {OWNER_ID}
    
    def save_admins(self):
        """Save admins to file"""
        with open(ADMINS_FILE, 'w', encoding='utf-8') as f:
            json.dump({"admins": list(self.admins)}, f, indent=2)
    
    def load_devs(self):
        """Load devs from file"""
        try:
            with open(DEVS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return set(data.get('devs', []))
        except FileNotFoundError:
            return set()
    
    def save_devs(self):
        """Save devs to file"""
        with open(DEVS_FILE, 'w', encoding='utf-8') as f:
            json.dump({"devs": list(self.devs)}, f, indent=2)
    
    def load_bot_state(self):
        """Load bot active state"""
        try:
            with open(BOT_STATE_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('active', True)
        except FileNotFoundError:
            return True
    
    def save_bot_state(self):
        """Save bot active state"""
        with open(BOT_STATE_FILE, 'w', encoding='utf-8') as f:
            json.dump({"active": self.bot_active}, f, indent=2)
    
    def load_bot_active_groups(self):
        """Load per-group bot active state"""
        try:
            with open(BOT_ACTIVE_GROUPS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_bot_active_groups(self):
        """Save per-group bot active state"""
        with open(BOT_ACTIVE_GROUPS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.bot_active_groups, f, indent=2)
    
    def load_messages(self):
        """Load messages from file"""
        try:
            with open(MESSAGES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return []
    
    def save_messages(self):
        """Save messages to file"""
        with open(MESSAGES_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.messages, f, ensure_ascii=False, indent=2)

    def load_deleted_message_store(self):
        """Load locally cached message snapshots for recall feature"""
        try:
            with open(DELETED_MESSAGES_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data if isinstance(data, dict) else {}
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_deleted_message_store(self):
        """Persist locally cached message snapshots"""
        with open(DELETED_MESSAGES_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.deleted_message_store, f, ensure_ascii=False, indent=2)

    def store_deleted_message_snapshot(self, chat_id, user_id, user_name, message_id, text, username=None, chat_title=None):
        """Store one message snapshot so it can be recalled after deletion"""
        if chat_id is None or user_id is None or message_id is None:
            return

        message_text = (text or '').strip()
        if not message_text:
            return

        chat_key = str(chat_id)
        message_key = str(message_id)
        chat_store = self.deleted_message_store.setdefault(chat_key, {})
        if not isinstance(chat_store, dict):
            chat_store = {}
            self.deleted_message_store[chat_key] = chat_store

        entry = chat_store.get(message_key, {})
        if not isinstance(entry, dict):
            entry = {}

        entry.update({
            'chat_id': chat_id,
            'chat_title': chat_title or entry.get('chat_title') or str(chat_id),
            'message_id': message_id,
            'user_id': user_id,
            'user_name': user_name or entry.get('user_name') or str(user_id),
            'username': username or entry.get('username'),
            'text': message_text,
            'created_at': entry.get('created_at') or datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
            'deleted': bool(entry.get('deleted', False)),
            'deleted_at': entry.get('deleted_at')
        })
        chat_store[message_key] = entry

        if len(chat_store) > DELETED_MESSAGE_HISTORY_LIMIT:
            sortable_keys = sorted(
                chat_store.keys(),
                key=lambda key: (chat_store[key].get('created_at', ''), int(key) if str(key).isdigit() else 0)
            )
            for old_key in sortable_keys[:-DELETED_MESSAGE_HISTORY_LIMIT]:
                chat_store.pop(old_key, None)

        self.save_deleted_message_store()

    def mark_message_deleted(self, chat_id, message_id):
        """Mark one cached message as deleted"""
        if chat_id is None or message_id is None:
            return

        chat_store = self.deleted_message_store.get(str(chat_id), {})
        if not isinstance(chat_store, dict):
            return

        entry = chat_store.get(str(message_id))
        if not isinstance(entry, dict):
            return

        entry['deleted'] = True
        entry['deleted_at'] = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
        self.save_deleted_message_store()

    def get_latest_deleted_message(self, chat_id, user_id=None):
        """Return the newest deleted snapshot for one chat/user"""
        chat_store = self.deleted_message_store.get(str(chat_id), {})
        if not isinstance(chat_store, dict):
            return None

        candidates = []
        for entry in chat_store.values():
            if not isinstance(entry, dict):
                continue
            if not entry.get('deleted'):
                continue
            if user_id is not None and entry.get('user_id') != user_id:
                continue
            if not (entry.get('text') or '').strip():
                continue
            candidates.append(entry)

        if not candidates:
            return None

        candidates.sort(key=lambda item: (item.get('deleted_at') or '', item.get('created_at') or '', item.get('message_id') or 0), reverse=True)
        return candidates[0]
    
    def load_spam_state(self):
        """Load spam state from file"""
        try:
            with open(SPAM_STATE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_spam_state(self):
        """Save spam state to file"""
        with open(SPAM_STATE_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.spam_state, f, indent=2)
    
    def load_backup_message_ids(self):
        """Load backup message IDs from file"""
        try:
            with open(BACKUP_MESSAGE_ID_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_backup_message_ids(self):
        """Save backup message IDs to file"""
        with open(BACKUP_MESSAGE_ID_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.backup_message_ids, f, indent=2)
    
    def load_hidden_users(self):
        """Load hidden users from file"""
        try:
            with open(HIDDEN_USERS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Convert string keys back to integers
                return {int(k): v for k, v in data.items()}
        except FileNotFoundError:
            return {}
    
    def save_hidden_users(self):
        """Save hidden users to file"""
        with open(HIDDEN_USERS_FILE, 'w', encoding='utf-8') as f:
            # Convert integer keys to strings for JSON
            json.dump({str(k): v for k, v in self.hidden_users.items()}, f, indent=2)

    def load_global_bans(self):
        """Load globally banned users"""
        try:
            with open(GLOBAL_BANS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data if isinstance(data, dict) else {}
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_global_bans(self):
        """Save globally banned users"""
        with open(GLOBAL_BANS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.global_bans, f, ensure_ascii=False, indent=2)

    def load_global_mutes(self):
        """Load globally muted users"""
        try:
            with open(GLOBAL_MUTES_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data if isinstance(data, dict) else {}
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_global_mutes(self):
        """Save globally muted users"""
        with open(GLOBAL_MUTES_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.global_mutes, f, ensure_ascii=False, indent=2)

    def update_username_cache(self, user):
        """Remember usernames for later moderation commands"""
        if not user:
            return

        username = getattr(user, 'username', None)
        if username:
            normalized = username.strip().lstrip('@').lower()
            if normalized:
                self.username_cache[normalized] = user.id
    
    def load_assistant_session(self):
        """Load assistant session data"""
        try:
            with open(ASSISTANT_SESSION_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_assistant_session(self):
        """Save assistant session data"""
        with open(ASSISTANT_SESSION_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.assistant_session, f, indent=2)
    
    def load_delete_keywords(self):
        """Load delete keywords from file"""
        try:
            with open(DELETE_KEYWORDS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return []
    
    def save_delete_keywords(self):
        """Save delete keywords to file"""
        with open(DELETE_KEYWORDS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.delete_keywords, f, ensure_ascii=False, indent=2)

    def load_welcome_settings(self):
        """Load per-group welcome/bye settings"""
        try:
            with open(WELCOME_SETTINGS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data if isinstance(data, dict) else {}
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_welcome_settings(self):
        """Save per-group welcome/bye settings"""
        with open(WELCOME_SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.welcome_settings, f, ensure_ascii=False, indent=2)

    def load_group_members(self):
        """Load tracked group members for tag-all fallback"""
        try:
            with open(GROUP_MEMBERS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data if isinstance(data, dict) else {}
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_group_members(self):
        """Save tracked group members"""
        with open(GROUP_MEMBERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.group_members, f, ensure_ascii=False, indent=2)

    def remember_group_member(self, chat_id, user):
        """Remember active group members for tag-all fallback"""
        if not user or getattr(user, 'is_bot', False):
            return

        chat_key = str(chat_id)
        if chat_key not in self.group_members or not isinstance(self.group_members[chat_key], dict):
            self.group_members[chat_key] = {}

        display_name = getattr(user, 'full_name', None) or getattr(user, 'first_name', None) or getattr(user, 'username', None) or str(user.id)
        self.update_username_cache(user)
        self.group_members[chat_key][str(user.id)] = {
            'name': display_name[:64],
            'username': getattr(user, 'username', None),
            'last_seen': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
        }
        self.save_group_members()

    def forget_group_member(self, chat_id, user_id):
        """Forget a member from local tracking when they leave"""
        chat_key = str(chat_id)
        user_key = str(user_id)
        members = self.group_members.get(chat_key)
        if isinstance(members, dict) and user_key in members:
            del members[user_key]
            if not members:
                del self.group_members[chat_key]
            self.save_group_members()

    def load_auto_learn_data(self):
        """Load auto learn phrases and suggestion state"""
        default_data = {
            "enabled": True,
            "threshold": AUTO_LEARN_TRIGGER_COUNT,
            "phrases": {}
        }

        try:
            with open(AUTO_LEARN_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if not isinstance(data, dict):
                    return default_data

                data.setdefault("enabled", True)
                data.setdefault("threshold", AUTO_LEARN_TRIGGER_COUNT)
                data.setdefault("phrases", {})

                if not isinstance(data.get("phrases"), dict):
                    data["phrases"] = {}
                if not isinstance(data.get("threshold"), int) or data["threshold"] < 1:
                    data["threshold"] = AUTO_LEARN_TRIGGER_COUNT

                return data
        except (FileNotFoundError, json.JSONDecodeError):
            return default_data

    def save_auto_learn_data(self):
        """Save auto learn phrases and suggestion state"""
        with open(AUTO_LEARN_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.auto_learn_data, f, ensure_ascii=False, indent=2)

    def load_chat_pattern_memory(self):
        """Load learned chat reply patterns"""
        default_data = {
            "enabled": True,
            "chats": {}
        }

        try:
            with open(CHAT_PATTERN_MEMORY_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)

            if not isinstance(data, dict):
                return default_data

            data.setdefault("enabled", True)
            data.setdefault("chats", {})
            if not isinstance(data.get("chats"), dict):
                data["chats"] = {}

            cleaned_chats = {}
            for chat_key, chat_store in data["chats"].items():
                if not isinstance(chat_store, dict):
                    chat_store = {}

                patterns = chat_store.get("patterns", {})
                if not isinstance(patterns, dict):
                    patterns = {}

                cleaned_patterns = {}
                for trigger_key, entry in patterns.items():
                    if not isinstance(entry, dict):
                        continue

                    responses = entry.get("responses", {})
                    if not isinstance(responses, dict):
                        responses = {}

                    cleaned_responses = {}
                    for response_key, response_entry in responses.items():
                        if not isinstance(response_entry, dict):
                            continue
                        response_text = (response_entry.get("text") or "").strip()
                        if not response_text:
                            continue
                        try:
                            response_count = int(response_entry.get("count", 0))
                        except (TypeError, ValueError):
                            response_count = 0

                        cleaned_responses[str(response_key)] = {
                            "text": response_text,
                            "count": max(0, response_count),
                            "last_seen": response_entry.get("last_seen", "")
                        }

                    cleaned_patterns[str(trigger_key)] = {
                        "trigger_text": (entry.get("trigger_text") or str(trigger_key)).strip(),
                        "count": max(0, int(entry.get("count", 0) or 0)),
                        "last_seen": entry.get("last_seen", ""),
                        "last_auto_used": entry.get("last_auto_used", ""),
                        "auto_used_count": max(0, int(entry.get("auto_used_count", 0) or 0)),
                        "source_user_ids": [int(uid) for uid in entry.get("source_user_ids", []) if isinstance(uid, int)],
                        "reply_user_ids": [int(uid) for uid in entry.get("reply_user_ids", []) if isinstance(uid, int)],
                        "responses": cleaned_responses
                    }

                cleaned_chats[str(chat_key)] = {
                    "patterns": cleaned_patterns
                }

            data["chats"] = cleaned_chats
            return data
        except (FileNotFoundError, json.JSONDecodeError):
            return default_data

    def save_chat_pattern_memory(self):
        """Save learned chat reply patterns"""
        with open(CHAT_PATTERN_MEMORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.chat_pattern_memory, f, ensure_ascii=False, indent=2)

    def ensure_chat_pattern_store(self, chat_id):
        """Get or initialize one chat pattern store"""
        chat_key = str(chat_id)
        chats = self.chat_pattern_memory.setdefault("chats", {})
        store = chats.get(chat_key)

        if not isinstance(store, dict):
            store = {"patterns": {}}
            chats[chat_key] = store

        if not isinstance(store.get("patterns"), dict):
            store["patterns"] = {}

        return store

    def clear_auto_learn_phrase(self, keyword):
        """Remove learned suggestion after filter is added manually"""
        normalized_keyword = normalize_auto_learn_text(keyword)
        phrases = self.auto_learn_data.setdefault("phrases", {})

        if normalized_keyword and normalized_keyword in phrases:
            del phrases[normalized_keyword]
            self.save_auto_learn_data()

    def get_auto_learn_threshold(self):
        """Get valid auto learn threshold"""
        threshold = self.auto_learn_data.get("threshold", AUTO_LEARN_TRIGGER_COUNT)
        return threshold if isinstance(threshold, int) and threshold > 0 else AUTO_LEARN_TRIGGER_COUNT

    def load_clone_data(self):
        """Load digital clone learning data"""
        default_data = {"users": {}}
        try:
            with open(CLONE_DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if not isinstance(data, dict):
                    return default_data
                users = data.get("users", {})
                if not isinstance(users, dict):
                    users = {}
                cleaned = {}
                for user_key, entry in users.items():
                    if not isinstance(entry, dict):
                        continue
                    cleaned[str(user_key)] = {
                        "user_id": int(entry.get("user_id", 0) or 0),
                        "username": entry.get("username") or "",
                        "display_name": entry.get("display_name") or "",
                        "phrases": [str(item).strip() for item in entry.get("phrases", []) if str(item).strip()][:CLONE_MAX_PHRASES],
                        "emojis": [str(item).strip() for item in entry.get("emojis", []) if str(item).strip()][:CLONE_MAX_EMOJIS],
                        "avg_length": float(entry.get("avg_length", 0) or 0),
                        "endings": [str(item).strip() for item in entry.get("endings", []) if str(item).strip()][:25],
                        "message_count": max(0, int(entry.get("message_count", 0) or 0)),
                        "last_learned": entry.get("last_learned") or ""
                    }
                return {"users": cleaned}
        except (FileNotFoundError, json.JSONDecodeError, ValueError, TypeError):
            return default_data

    def save_clone_data(self):
        """Save digital clone learning data"""
        with open(CLONE_DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.clone_data, f, ensure_ascii=False, indent=2)

    def load_clone_chat_state(self):
        """Load per-chat digital clone state"""
        try:
            with open(CLONE_CHAT_STATE_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data if isinstance(data, dict) else {}
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_clone_chat_state(self):
        """Save per-chat digital clone state"""
        with open(CLONE_CHAT_STATE_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.clone_chat_state, f, ensure_ascii=False, indent=2)

    def learn_user_style_for_clone(self, user_id: int, username: str, display_name: str, message_text: str):
        """Passively learn one user's speaking style"""
        text = (message_text or '').strip()
        if len(text) < 2:
            return

        user_key = str(user_id)
        users = self.clone_data.setdefault("users", {})
        entry = users.get(user_key, {
            "user_id": user_id,
            "username": username or "",
            "display_name": display_name or str(user_id),
            "phrases": [],
            "emojis": [],
            "avg_length": 0.0,
            "endings": [],
            "message_count": 0,
            "last_learned": ""
        })

        entry["user_id"] = user_id
        if username:
            entry["username"] = username
        if display_name:
            entry["display_name"] = display_name

        entry["message_count"] = int(entry.get("message_count", 0) or 0) + 1
        count = entry["message_count"]
        old_avg = float(entry.get("avg_length", 0) or 0)
        entry["avg_length"] = round(((old_avg * (count - 1)) + len(text)) / count, 1)

        emoji_pattern = re.compile(
            u"[😀-🙏"
            u"🌀-🗿"
            u"🚀-🛿"
            u"🤀-🧿"
            u"🩰-🫿"
            u"☀-⛿✀-➿]+",
            flags=re.UNICODE
        )
        found_emojis = emoji_pattern.findall(text)
        if found_emojis:
            emojis = entry.setdefault("emojis", [])
            for emoji in found_emojis:
                if emoji not in emojis:
                    emojis.append(emoji)
            entry["emojis"] = emojis[-CLONE_MAX_EMOJIS:]

        if 3 <= len(text) <= 80:
            phrases = entry.setdefault("phrases", [])
            if text not in phrases:
                phrases.append(text)
            entry["phrases"] = phrases[-CLONE_MAX_PHRASES:]

        words = text.split()
        if words:
            ending = words[-1]
            endings = entry.setdefault("endings", [])
            if ending not in endings:
                endings.append(ending)
            entry["endings"] = endings[-25:]

        entry["last_learned"] = datetime.now().isoformat(timespec='seconds')
        users[user_key] = entry

        if count % 5 == 0:
            self.save_clone_data()

    def generate_clone_reply(self, user_id: int, incoming_text: str = "") -> str:
        """Generate one reply using cloned user's style"""
        entry = self.clone_data.get("users", {}).get(str(user_id))
        if not isinstance(entry, dict):
            return ""

        phrases = [item for item in entry.get("phrases", []) if isinstance(item, str) and item.strip()]
        emojis = [item for item in entry.get("emojis", []) if isinstance(item, str) and item.strip()]
        endings = [item for item in entry.get("endings", []) if isinstance(item, str) and item.strip()]
        if not phrases:
            return ""

        normalized_incoming = normalize_auto_learn_text(incoming_text or "")
        matched_phrase = ""
        if normalized_incoming:
            for phrase in reversed(phrases[-20:]):
                normalized_phrase = normalize_auto_learn_text(phrase)
                if normalized_phrase and any(token in normalized_phrase for token in normalized_incoming.split()[:3]):
                    matched_phrase = phrase
                    break

        base_text = matched_phrase or random.choice(phrases)
        reply_text = base_text.strip()
        if endings and random.random() < 0.25:
            ending = random.choice(endings)
            if ending and not reply_text.endswith(ending):
                reply_text = f"{reply_text} {ending}".strip()
        if emojis and random.random() < 0.45:
            emoji = random.choice(emojis)
            if emoji and emoji not in reply_text:
                reply_text = f"{reply_text} {emoji}".strip()
        return reply_text[:CHAT_PATTERN_MAX_REPLY_LENGTH]

    def is_clone_chat_enabled(self, chat_id: int) -> bool:
        state = self.clone_chat_state.get(str(chat_id), {})
        return bool(state.get("enabled", False))

    def get_clone_user_id_for_chat(self, chat_id: int):
        state = self.clone_chat_state.get(str(chat_id), {})
        clone_user_id = state.get("clone_user_id")
        if not state.get("enabled") or not clone_user_id:
            return None
        try:
            return int(clone_user_id)
        except (TypeError, ValueError):
            return None

    def get_clone_state_for_chat(self, chat_id: int):
        return self.clone_chat_state.get(str(chat_id), {})

    def set_thought_reply_cache(self, chat_id: int, user_id: int, trigger_text: str, reply_text: str):
        if not trigger_text or not reply_text:
            return
        try:
            now_ts = asyncio.get_running_loop().time()
        except RuntimeError:
            now_ts = 0.0
        self.thought_reply_cache[f"{chat_id}:{user_id}"] = {
            "trigger": trigger_text,
            "reply": reply_text,
            "ts": now_ts
        }

    def pop_thought_reply(self, chat_id: int, user_id: int, incoming_text: str) -> str:
        cache_key = f"{chat_id}:{user_id}"
        entry = self.thought_reply_cache.get(cache_key)
        if not isinstance(entry, dict):
            return ""

        try:
            now_ts = asyncio.get_running_loop().time()
        except RuntimeError:
            now_ts = 0.0

        if now_ts and (now_ts - float(entry.get("ts", 0) or 0)) > THOUGHT_REPLY_CACHE_TTL_SECONDS:
            self.thought_reply_cache.pop(cache_key, None)
            return ""

        trigger_text = entry.get("trigger", "")
        if trigger_text and incoming_text:
            similarity = compute_chat_pattern_similarity(
                normalize_chat_pattern_text(incoming_text),
                normalize_chat_pattern_text(trigger_text)
            )
            if similarity >= 0.72:
                self.thought_reply_cache.pop(cache_key, None)
                return (entry.get("reply") or "").strip()

        self.thought_reply_cache.pop(cache_key, None)
        return ""
    
    def is_admin(self, user_id):
        """Check if user is admin"""
        return user_id in self.admins or user_id == OWNER_ID or user_id in self.devs
    
    def is_dev(self, user_id):
        """Check if user is dev"""
        return user_id in self.devs or user_id == OWNER_ID
    
    def initialize_default_filters(self):
        """Initialize with default filters if none exist"""
        if not self.filters:
            default_filters = {
                "hi": "hiမနေနဲ့ဝင်လုံး",
                "မင်းကဘယ်သူလည်း": "Auto Reply Ai Bot ပါ",
                "မင်းကဘယ်ကလည်း": "Ai ပါ တိကျတဲ့တည်နေရာမရှိပါဘူး",
                "bot owner ကဘယ်သူလည်း": "@Ziceko_gojo",
                "basket ဆော့မယ်": "မွဲးမှာသေခြာတယ်မင်း",
                "ကိုမေကိုလိုး": "မင်းအမေမင်းပြန်လိုးလိုက်",
                "ဖာသည်မ": "နင်လားဖာသည်မကစပြဲးမယ်သတိထားပြီးခံ",
                "ဖာသယ်မ": "နင်လားဖာသည်မကစပြဲးမယ်သတိထားပြီးခံ",
                "စပ": "ပြပြမသာမ",
                "စပ့": "ပြပြမသာမ",
                "ချပ": "ပြပြမသာမ",
                "စဖုတ်": "ပါလားပြ",
                "aww": "ဘာဖြစ်တာလည်းအဲ့ဒါက",
                "ဖေလိုးမ": "နင့်အဖေကနင့်ကိုလိုးလိုက်တာလား",
                "ဖလမ": "နင့်အဖေကနင့်ကိုလိုးလိုက်တာလား",
                "နင်နော်": "အေးပါပြေား",
                "ထမင်းစားပြီးပြီလား": "ဘာလုပ်မလို့လည်းကြွေးမလို့လား",
                "ဂွင်းထုပြ": "ရော့လေအဲ့မှာလပြွတ်ကြီး",
            }
            self.filters = default_filters
            self.save_filters()

# Initialize bot instance
bot_instance = AutoReplyBot()


def load_assistant_features_data():
    """Load assistant feature toggle and watch state"""
    defaults = {
        "online": True,
        "protect": False,
        "watch": {}
    }
    try:
        with open(ASSISTANT_FEATURES_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if not isinstance(data, dict):
                return defaults
            defaults.update({k: v for k, v in data.items() if k in defaults})
            if not isinstance(defaults.get("watch"), dict):
                defaults["watch"] = {}
            return defaults
    except (FileNotFoundError, json.JSONDecodeError):
        return defaults


def save_assistant_features_data():
    """Persist assistant feature toggle and watch state"""
    with open(ASSISTANT_FEATURES_FILE, 'w', encoding='utf-8') as f:
        json.dump(getattr(bot_instance, 'assistant_features', {}), f, ensure_ascii=False, indent=2)


bot_instance.assistant_features = load_assistant_features_data()
bot_instance.assistant_panel_context = {}
bot_instance.assistant_watch_cooldowns = {}
bot_instance.assistant_protect_cooldowns = {}


def load_report_cooldowns():
    """Load report cooldown timestamps"""
    try:
        with open(REPORT_COOLDOWN_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_report_cooldowns():
    """Persist report cooldown timestamps"""
    with open(REPORT_COOLDOWN_FILE, 'w', encoding='utf-8') as f:
        json.dump(report_cooldowns, f, ensure_ascii=False, indent=2)


report_cooldowns = load_report_cooldowns()


def resolve_bot_client(context_or_bot):
    """Accept Context or Bot object and return Bot client"""
    return getattr(context_or_bot, 'bot', context_or_bot)


def now_in_report_timezone():
    """Current datetime in report timezone"""
    return datetime.now(REPORT_TIMEZONE)


def normalize_datetime_to_report_timezone(dt_obj):
    """Normalize naive or aware datetime into report timezone"""
    if dt_obj is None:
        return now_in_report_timezone()
    if dt_obj.tzinfo is None:
        dt_obj = dt_obj.replace(tzinfo=timezone.utc)
    return dt_obj.astimezone(REPORT_TIMEZONE)


def get_report_day_key(dt_obj=None):
    """Return YYYY-MM-DD key in report timezone"""
    return normalize_datetime_to_report_timezone(dt_obj).strftime('%Y-%m-%d')


def load_group_activity_data():
    """Load per-group daily activity statistics"""
    try:
        with open(GROUP_ACTIVITY_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_group_activity_data():
    """Save per-group daily activity statistics"""
    with open(GROUP_ACTIVITY_FILE, 'w', encoding='utf-8') as f:
        json.dump(bot_instance.group_activity, f, ensure_ascii=False, indent=2)


def load_group_report_settings_data():
    """Load per-group report delivery settings"""
    try:
        with open(GROUP_REPORT_SETTINGS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_group_report_settings_data():
    """Save per-group report delivery settings"""
    with open(GROUP_REPORT_SETTINGS_FILE, 'w', encoding='utf-8') as f:
        json.dump(bot_instance.group_report_settings, f, ensure_ascii=False, indent=2)


def save_group_activity_if_needed(force=False):
    """Throttle activity file writes to reduce disk usage"""
    now_ts = datetime.now(timezone.utc).timestamp()
    last_saved = getattr(bot_instance, 'group_activity_last_saved_ts', 0.0)
    is_dirty = getattr(bot_instance, 'group_activity_dirty', False)

    if not force and not is_dirty and last_saved:
        return

    if force or (now_ts - last_saved) >= 10:
        save_group_activity_data()
        bot_instance.group_activity_last_saved_ts = now_ts
        bot_instance.group_activity_dirty = False
    else:
        bot_instance.group_activity_dirty = True


def ensure_group_report_settings(chat_id):
    """Get or initialize report settings for one group"""
    chat_key = str(chat_id)
    current = bot_instance.group_report_settings.get(chat_key, {})
    if not isinstance(current, dict):
        current = {}

    defaults = {
        'enabled': True,
        'mode': 'both',
        'target_type': 'private',
        'target_chat_id': None,
        'channel_title': '',
        'last_daily_report_date': '',
        'last_weekly_report_end': ''
    }

    changed = False
    for key, value in defaults.items():
        if key not in current:
            current[key] = value
            changed = True

    if current.get('mode') not in {'daily', 'weekly', 'both', 'off'}:
        current['mode'] = 'both'
        changed = True

    if current.get('target_type') not in {'private', 'channel'}:
        current['target_type'] = 'private'
        changed = True

    bot_instance.group_report_settings[chat_key] = current
    if changed:
        save_group_report_settings_data()
    return current


def ensure_group_activity_store(chat_id, chat_title=''):
    """Get or initialize activity container for one group"""
    chat_key = str(chat_id)
    chat_store = bot_instance.group_activity.get(chat_key)
    if not isinstance(chat_store, dict):
        chat_store = {}

    if not isinstance(chat_store.get('daily'), dict):
        chat_store['daily'] = {}

    if chat_title:
        chat_store['title'] = chat_title[:128]
    else:
        chat_store.setdefault('title', f'Group {chat_id}')

    bot_instance.group_activity[chat_key] = chat_store
    return chat_store


def prune_group_activity(chat_id, keep_days=35):
    """Keep only recent daily activity buckets"""
    chat_store = ensure_group_activity_store(chat_id)
    daily_data = chat_store.get('daily', {})
    if len(daily_data) <= keep_days:
        return

    ordered_keys = sorted(daily_data.keys())
    removable = ordered_keys[:-keep_days]
    for day_key in removable:
        daily_data.pop(day_key, None)


def ensure_group_activity_day(chat_id, chat_title='', day_key=None):
    """Get or initialize one day's activity bucket"""
    chat_store = ensure_group_activity_store(chat_id, chat_title)
    day_key = day_key or get_report_day_key()
    daily_data = chat_store.setdefault('daily', {})

    if day_key not in daily_data or not isinstance(daily_data[day_key], dict):
        daily_data[day_key] = {
            'new_members': 0,
            'left_members': 0,
            'message_counts': {}
        }

    bucket = daily_data[day_key]
    bucket.setdefault('new_members', 0)
    bucket.setdefault('left_members', 0)
    if not isinstance(bucket.get('message_counts'), dict):
        bucket['message_counts'] = {}

    prune_group_activity(chat_id)
    return bucket


def record_group_join(chat_id, user, chat_title=''):
    """Record one joined member event"""
    if not user or getattr(user, 'is_bot', False):
        return
    bucket = ensure_group_activity_day(chat_id, chat_title)
    bucket['new_members'] = int(bucket.get('new_members', 0)) + 1
    bot_instance.group_activity_dirty = True
    save_group_activity_if_needed()


def record_group_leave(chat_id, user, chat_title=''):
    """Record one left member event"""
    if not user or getattr(user, 'is_bot', False):
        return
    bucket = ensure_group_activity_day(chat_id, chat_title)
    bucket['left_members'] = int(bucket.get('left_members', 0)) + 1
    bot_instance.group_activity_dirty = True
    save_group_activity_if_needed()


def record_group_message(chat_id, user, chat_title=''):
    """Record one member message for top-active ranking"""
    if not user or getattr(user, 'is_bot', False):
        return

    bucket = ensure_group_activity_day(chat_id, chat_title)
    message_counts = bucket.setdefault('message_counts', {})
    user_key = str(user.id)
    entry = message_counts.get(user_key, {})
    entry['count'] = int(entry.get('count', 0)) + 1
    entry['username'] = getattr(user, 'username', None) or entry.get('username', '')
    display_name = getattr(user, 'full_name', None) or getattr(user, 'first_name', None) or getattr(user, 'username', None) or str(user.id)
    entry['name'] = str(display_name)[:64]
    message_counts[user_key] = entry

    bot_instance.group_activity_dirty = True
    save_group_activity_if_needed()


def get_group_activity_bucket(chat_id, day_key):
    """Fetch one day's activity bucket without creating extra data"""
    chat_store = bot_instance.group_activity.get(str(chat_id), {})
    if not isinstance(chat_store, dict):
        return {}
    daily_data = chat_store.get('daily', {})
    if not isinstance(daily_data, dict):
        return {}
    bucket = daily_data.get(day_key, {})
    return bucket if isinstance(bucket, dict) else {}


def build_top_active_members(chat_id, day_keys):
    """Aggregate top active members across one or more day buckets"""
    aggregated = {}

    for day_key in day_keys:
        bucket = get_group_activity_bucket(chat_id, day_key)
        message_counts = bucket.get('message_counts', {})
        if not isinstance(message_counts, dict):
            continue

        for user_key, entry in message_counts.items():
            if not isinstance(entry, dict):
                continue
            agg = aggregated.get(user_key, {'count': 0, 'username': '', 'name': user_key})
            agg['count'] += int(entry.get('count', 0))
            if entry.get('username'):
                agg['username'] = entry.get('username')
            if entry.get('name'):
                agg['name'] = entry.get('name')
            aggregated[user_key] = agg

    top_members = sorted(aggregated.values(), key=lambda item: item.get('count', 0), reverse=True)
    return top_members[:REPORT_TOP_ACTIVE_MEMBERS_LIMIT]


def format_top_member_label(member_entry):
    """Return readable label for report list"""
    username = str(member_entry.get('username') or '').strip()
    if username:
        return f"@{username.lstrip('@')}"
    return member_entry.get('name', 'Unknown User')


def format_bot_uptime_text():
    """Human readable bot uptime"""
    delta = datetime.now(timezone.utc) - BOT_RUNTIME_STARTED_AT
    total_seconds = int(delta.total_seconds())
    days = total_seconds // 86400
    hours = (total_seconds % 86400) // 3600
    minutes = (total_seconds % 3600) // 60

    if days > 0:
        return f"{days} days {hours} hours"
    if hours > 0:
        return f"{hours} hours {minutes} minutes"
    return f"{minutes} minutes"


def build_group_report_text(chat_title, chat_id, report_type='daily', reference_day=None):
    """Build daily or weekly summary report text"""
    reference_day = normalize_datetime_to_report_timezone(reference_day)

    if report_type == 'weekly':
        end_day = reference_day
        start_day = end_day - timedelta(days=6)
        day_keys = [get_report_day_key(start_day + timedelta(days=offset)) for offset in range(7)]
        new_members = 0
        left_members = 0
        for day_key in day_keys:
            bucket = get_group_activity_bucket(chat_id, day_key)
            new_members += int(bucket.get('new_members', 0))
            left_members += int(bucket.get('left_members', 0))
        top_members = build_top_active_members(chat_id, day_keys)
        header = '📊 Weekly Group Report'
        period_text = f"{start_day.strftime('%Y-%m-%d')} to {end_day.strftime('%Y-%m-%d')}"
    else:
        day_key = get_report_day_key(reference_day)
        bucket = get_group_activity_bucket(chat_id, day_key)
        new_members = int(bucket.get('new_members', 0))
        left_members = int(bucket.get('left_members', 0))
        top_members = build_top_active_members(chat_id, [day_key])
        header = '📊 Daily Group Report'
        period_text = reference_day.strftime('%Y-%m-%d')

    top_lines = []
    if top_members:
        for index, member in enumerate(top_members, start=1):
            top_lines.append(f"{index}. {format_top_member_label(member)} - {member.get('count', 0)} messages")
    else:
        top_lines.append('No active members recorded')

    report_lines = [
        header,
        '',
        f"🏷 Group: {chat_title}",
        f"🆔 Group ID: {chat_id}",
        f"🗓 Period: {period_text}",
        '',
        f"👥 New Members: {new_members}",
        f"🚪 Left Members: {left_members}",
        '',
        '🔥 Top Active Members:',
        *top_lines,
        '',
        f"🤖 Bot Uptime: {format_bot_uptime_text()}"
    ]
    return '\n'.join(report_lines)


async def get_group_report_recipients(bot, chat_id):
    """Return unique admin PM targets for one group"""
    recipients = []
    try:
        admin_members = await bot.get_chat_administrators(chat_id)
        for member in admin_members:
            admin_user = getattr(member, 'user', None)
            if not admin_user or getattr(admin_user, 'is_bot', False):
                continue
            if admin_user.id not in recipients:
                recipients.append(admin_user.id)
    except Exception as e:
        logger.error(f"Failed to get group administrators for report: {e}")
    return recipients


async def send_group_summary_report(context_or_bot, chat_id, report_type='daily', reference_day=None, force=False, update_last_sent=True):
    """Deliver one summary report to admins or configured channel"""
    bot = resolve_bot_client(context_or_bot)
    settings = ensure_group_report_settings(chat_id)

    if not force and (not settings.get('enabled', True) or settings.get('mode') == 'off'):
        return False

    try:
        chat = await bot.get_chat(chat_id)
        chat_title = getattr(chat, 'title', None) or getattr(chat, 'full_name', None) or f'Group {chat_id}'
    except Exception:
        chat_title = bot_instance.group_activity.get(str(chat_id), {}).get('title', f'Group {chat_id}')

    report_text = build_group_report_text(chat_title, chat_id, report_type=report_type, reference_day=reference_day)

    delivered = 0
    if settings.get('target_type') == 'channel' and settings.get('target_chat_id'):
        try:
            await bot.send_message(chat_id=settings['target_chat_id'], text=report_text)
            delivered += 1
        except Exception as e:
            logger.error(f"Channel report send error for {chat_id}: {e}")

    if delivered == 0:
        recipients = await get_group_report_recipients(bot, chat_id)
        for recipient_id in recipients:
            try:
                await bot.send_message(chat_id=recipient_id, text=report_text)
                delivered += 1
            except Exception as e:
                logger.warning(f"Private report send failed to {recipient_id}: {e}")

    if delivered == 0:
        logger.warning(f"No successful recipients for {report_type} report in group {chat_id}")
        return False

    if update_last_sent:
        if report_type == 'daily':
            settings['last_daily_report_date'] = get_report_day_key(reference_day)
        else:
            settings['last_weekly_report_end'] = get_report_day_key(reference_day)
        save_group_report_settings_data()
    return True


async def run_due_scheduled_group_reports(context_or_bot):
    """Send pending daily and weekly reports at startup and midnight"""
    bot = resolve_bot_client(context_or_bot)
    current_local = now_in_report_timezone()
    report_day = current_local - timedelta(days=1)
    report_day_key = get_report_day_key(report_day)

    candidate_chat_keys = set(bot_instance.group_report_settings.keys()) | set(bot_instance.group_activity.keys())

    for chat_key in list(candidate_chat_keys):
        try:
            chat_id = int(chat_key)
        except ValueError:
            continue

        settings = ensure_group_report_settings(chat_id)
        if not settings.get('enabled', True) or settings.get('mode') == 'off':
            continue

        mode = settings.get('mode', 'both')
        if mode in {'daily', 'both'} and settings.get('last_daily_report_date') != report_day_key:
            await send_group_summary_report(bot, chat_id, report_type='daily', reference_day=report_day)

        if current_local.weekday() == 0 and mode in {'weekly', 'both'} and settings.get('last_weekly_report_end') != report_day_key:
            await send_group_summary_report(bot, chat_id, report_type='weekly', reference_day=report_day)


async def scheduled_group_report_loop(context_or_bot):
    """Background scheduler for automatic daily and weekly reports"""
    bot = resolve_bot_client(context_or_bot)
    await asyncio.sleep(15)

    while True:
        try:
            await run_due_scheduled_group_reports(bot)
        except Exception as e:
            logger.error(f"Scheduled report loop error: {e}")

        now_local = now_in_report_timezone()
        next_midnight = datetime.combine(
            (now_local + timedelta(days=1)).date(),
            time(hour=0, minute=0, tzinfo=REPORT_TIMEZONE)
        )
        sleep_seconds = max(30, int((next_midnight - now_local).total_seconds()))
        await asyncio.sleep(sleep_seconds)


async def group_activity_flush_task():
    """Persist pending group activity periodically"""
    while True:
        try:
            if getattr(bot_instance, 'group_activity_dirty', False):
                save_group_activity_if_needed(force=True)
        except Exception as e:
            logger.error(f"Group activity flush error: {e}")
        await asyncio.sleep(30)


bot_instance.group_activity = load_group_activity_data()
bot_instance.group_report_settings = load_group_report_settings_data()
bot_instance.group_activity_dirty = False
bot_instance.group_activity_last_saved_ts = 0.0


def get_filter_type(filter_data):
    """Return filter type for both legacy string filters and new media filters"""
    if isinstance(filter_data, dict):
        return filter_data.get("type", "text")
    return "text"


def get_filter_text(filter_data):
    """Extract text reply from filter data"""
    if isinstance(filter_data, dict):
        return filter_data.get("text", "")
    return filter_data if isinstance(filter_data, str) else str(filter_data)


def normalize_auto_learn_text(text):
    """Normalize text for auto learn matching"""
    if not text:
        return ""
    return re.sub(r'\s+', ' ', text).strip().lower()


def keyword_exists_in_filters(text):
    """Check whether a keyword already exists in filters"""
    normalized_text = normalize_auto_learn_text(text)
    if not normalized_text:
        return True

    for keyword in bot_instance.filters.keys():
        if normalize_auto_learn_text(keyword) == normalized_text:
            return True
    return False


def should_track_auto_learn_text(text):
    """Validate whether message text is suitable for auto learn"""
    if not text:
        return False

    cleaned = text.strip()
    if not cleaned or cleaned.startswith('/'):
        return False
    if '\n' in cleaned or '\r' in cleaned:
        return False
    if len(cleaned) < AUTO_LEARN_MIN_LENGTH or len(cleaned) > AUTO_LEARN_MAX_LENGTH:
        return False
    if re.search(r'https?://|t\.me/|telegram\.me/', cleaned, re.IGNORECASE):
        return False

    letter_count = len(re.findall(r'[A-Za-z0-9က-႟]', cleaned))
    return letter_count >= 2


def normalize_chat_pattern_text(text):
    """Normalize text for learned chat pattern matching"""
    cleaned = normalize_auto_learn_text(text or "")
    if not cleaned:
        return ""

    cleaned = re.sub(r'[^0-9A-Za-zက-႟\s]+', ' ', cleaned)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned


def is_valid_chat_pattern_trigger(text):
    """Validate whether original user message can be used as a memory trigger"""
    if not text:
        return False

    cleaned = text.strip()
    if not cleaned or cleaned.startswith('/'):
        return False
    if '\n' in cleaned or '\r' in cleaned:
        return False
    if len(cleaned) < AUTO_LEARN_MIN_LENGTH or len(cleaned) > CHAT_PATTERN_MAX_INPUT_LENGTH:
        return False
    if re.search(r'https?://|t\.me/|telegram\.me/', cleaned, re.IGNORECASE):
        return False

    return bool(normalize_chat_pattern_text(cleaned))


def is_valid_chat_pattern_reply_text(text):
    """Validate whether a human reply can be stored as memory"""
    if not text:
        return False

    cleaned = text.strip()
    if not cleaned or cleaned.startswith('/'):
        return False
    if len(cleaned) > CHAT_PATTERN_MAX_REPLY_LENGTH:
        return False
    if re.search(r'https?://|t\.me/|telegram\.me/', cleaned, re.IGNORECASE):
        return False

    return bool(normalize_chat_pattern_text(cleaned))


def compute_chat_pattern_similarity(source_text, target_text):
    """Compute similarity score between message text and stored trigger"""
    source = normalize_chat_pattern_text(source_text)
    target = normalize_chat_pattern_text(target_text)

    if not source or not target:
        return 0.0
    if source == target:
        return 1.0

    ratio = SequenceMatcher(None, source, target).ratio()
    if source in target or target in source:
        shorter = min(len(source), len(target))
        longer = max(len(source), len(target))
        if longer:
            ratio = max(ratio, shorter / longer)

    return ratio


def choose_learned_pattern_response(pattern_entry):
    """Pick a response from learned memory using weighted counts"""
    responses = pattern_entry.get("responses", {})
    weighted_pool = []

    for response_entry in responses.values():
        if not isinstance(response_entry, dict):
            continue

        response_text = (response_entry.get("text") or "").strip()
        try:
            response_count = int(response_entry.get("count", 0))
        except (TypeError, ValueError):
            response_count = 0

        if response_text and response_count > 0:
            weighted_pool.extend([response_text] * min(response_count, 10))

    if not weighted_pool:
        return ""

    return random.choice(weighted_pool)


async def learn_chat_reply_pattern(update: Update):
    """Learn User A message -> User B reply conversation patterns automatically"""
    if not bot_instance.chat_pattern_memory.get("enabled", True):
        return
    if not update.message or not update.message.reply_to_message:
        return
    if not update.effective_chat or not update.effective_user or update.effective_user.is_bot:
        return

    replied_message = update.message.reply_to_message
    replied_user = getattr(replied_message, 'from_user', None)
    if not replied_user or replied_user.is_bot:
        return
    if replied_user.id == update.effective_user.id:
        return

    trigger_text = (replied_message.text or replied_message.caption or "").strip()
    reply_text = (update.message.text or update.message.caption or "").strip()

    if not is_valid_chat_pattern_trigger(trigger_text):
        return
    if not is_valid_chat_pattern_reply_text(reply_text):
        return

    trigger_key = normalize_chat_pattern_text(trigger_text)
    reply_key = normalize_chat_pattern_text(reply_text)
    if not trigger_key or not reply_key:
        return

    store = bot_instance.ensure_chat_pattern_store(update.effective_chat.id)
    patterns = store.setdefault("patterns", {})
    now_text = datetime.now().isoformat(timespec='seconds')

    entry = patterns.get(trigger_key, {
        "trigger_text": trigger_text,
        "count": 0,
        "last_seen": "",
        "last_auto_used": "",
        "auto_used_count": 0,
        "source_user_ids": [],
        "reply_user_ids": [],
        "responses": {}
    })

    entry["trigger_text"] = entry.get("trigger_text") or trigger_text
    entry["count"] = int(entry.get("count", 0) or 0) + 1
    entry["last_seen"] = now_text

    source_user_ids = entry.setdefault("source_user_ids", [])
    if replied_user.id not in source_user_ids:
        source_user_ids.append(replied_user.id)
        entry["source_user_ids"] = source_user_ids[-20:]

    reply_user_ids = entry.setdefault("reply_user_ids", [])
    if update.effective_user.id not in reply_user_ids:
        reply_user_ids.append(update.effective_user.id)
        entry["reply_user_ids"] = reply_user_ids[-20:]

    responses = entry.setdefault("responses", {})
    response_entry = responses.get(reply_key, {
        "text": reply_text,
        "count": 0,
        "last_seen": ""
    })
    response_entry["text"] = response_entry.get("text") or reply_text
    response_entry["count"] = int(response_entry.get("count", 0) or 0) + 1
    response_entry["last_seen"] = now_text
    responses[reply_key] = response_entry

    if len(responses) > CHAT_PATTERN_MAX_RESPONSES_PER_TRIGGER:
        sorted_items = sorted(
            responses.items(),
            key=lambda item: (int(item[1].get("count", 0) or 0), item[1].get("last_seen", "")),
            reverse=True
        )
        entry["responses"] = dict(sorted_items[:CHAT_PATTERN_MAX_RESPONSES_PER_TRIGGER])

    patterns[trigger_key] = entry
    bot_instance.save_chat_pattern_memory()


async def reply_from_learned_chat_pattern(update: Update, context: ContextTypes.DEFAULT_TYPE, message_text: str) -> bool:
    """Reply using stored chat memory before random smart replies"""
    if not bot_instance.chat_pattern_memory.get("enabled", True):
        return False
    if not update.message or not update.effective_chat or not update.effective_user or update.effective_user.is_bot:
        return False
    if not is_valid_chat_pattern_trigger(message_text):
        return False

    store = bot_instance.ensure_chat_pattern_store(update.effective_chat.id)
    patterns = store.get("patterns", {})
    if not patterns:
        return False

    incoming_key = normalize_chat_pattern_text(message_text)
    if not incoming_key:
        return False

    cooldown_key = f"{update.effective_chat.id}:{update.effective_user.id}:{incoming_key}"
    now_ts = asyncio.get_running_loop().time()
    last_ts = bot_instance.learned_reply_cooldowns.get(cooldown_key, 0)
    if now_ts - last_ts < CHAT_PATTERN_REPLY_COOLDOWN_SECONDS:
        return False

    candidates = []
    exact_entry = patterns.get(incoming_key)
    if isinstance(exact_entry, dict) and int(exact_entry.get("count", 0) or 0) >= CHAT_PATTERN_EXACT_MIN_COUNT:
        candidates.append((1.0, int(exact_entry.get("count", 0) or 0), exact_entry))

    if not candidates:
        for trigger_key, entry in patterns.items():
            if not isinstance(entry, dict):
                continue
            learn_count = int(entry.get("count", 0) or 0)
            if learn_count < CHAT_PATTERN_FUZZY_MIN_COUNT:
                continue

            similarity = compute_chat_pattern_similarity(incoming_key, trigger_key)
            if similarity >= CHAT_PATTERN_SIMILARITY_THRESHOLD:
                candidates.append((similarity, learn_count, entry))

    if not candidates:
        return False

    candidates.sort(key=lambda item: (item[0], item[1]), reverse=True)
    best_entry = candidates[0][2]
    reply_text = choose_learned_pattern_response(best_entry)
    if not reply_text:
        return False

    bot_instance.learned_reply_cooldowns[cooldown_key] = now_ts
    best_entry["last_auto_used"] = datetime.now().isoformat(timespec='seconds')
    best_entry["auto_used_count"] = int(best_entry.get("auto_used_count", 0) or 0) + 1
    bot_instance.save_chat_pattern_memory()

    await update.message.reply_text(reply_text)
    return True


async def process_auto_learn_suggestion(update: Update, context: ContextTypes.DEFAULT_TYPE, message_text: str):
    """Learn repeated user phrases and suggest new filters automatically"""
    if not is_group_chat(update):
        return
    if not bot_instance.auto_learn_data.get("enabled", True):
        return
    if not should_track_auto_learn_text(message_text):
        return
    if keyword_exists_in_filters(message_text):
        return

    normalized_text = normalize_auto_learn_text(message_text)
    if not normalized_text:
        return

    phrases = bot_instance.auto_learn_data.setdefault("phrases", {})
    entry = phrases.get(normalized_text, {
        "original_text": message_text.strip(),
        "count": 0,
        "user_ids": [],
        "suggested": False,
        "last_seen": "",
        "chat_id": ""
    })

    if not isinstance(entry.get("user_ids"), list):
        entry["user_ids"] = []

    entry["count"] = int(entry.get("count", 0)) + 1
    if not entry.get("original_text"):
        entry["original_text"] = message_text.strip()

    user_id = update.effective_user.id
    if user_id not in entry["user_ids"]:
        entry["user_ids"].append(user_id)
        entry["user_ids"] = entry["user_ids"][-20:]

    entry["last_seen"] = datetime.now().isoformat(timespec='seconds')
    entry["chat_id"] = str(update.effective_chat.id)
    phrases[normalized_text] = entry

    threshold = bot_instance.get_auto_learn_threshold()
    unique_user_count = len(entry["user_ids"])
    should_suggest = (
        entry["count"] >= threshold
        and unique_user_count >= min(2, threshold)
        and not entry.get("suggested", False)
    )

    if should_suggest:
        entry["suggested"] = True
        phrases[normalized_text] = entry

    bot_instance.save_auto_learn_data()

    if should_suggest:
        keyword_text = entry["original_text"]
        default_reply = "hello" if any(word in normalized_text for word in ["hi", "hello", "hey", "bro"]) else "reply here"
        suggestion_text = (
            "💡 <b>Auto suggestion</b>\n"
            "ဒီ keyword ကို filter ထည့်မည်?\n\n"
            f"🔑 Keyword: <code>{html.escape(keyword_text)}</code>\n"
            f"📊 Seen: <b>{entry['count']}</b> times / <b>{unique_user_count}</b> users\n"
            f"🛠 Example: <code>/filter {html.escape(keyword_text)} = {html.escape(default_reply)}</code>\n"
            "✅ Admin က command ကို copy လုပ်ပြီး filter တန်းထည့်နိုင်ပါတယ်။"
        )
        await update.message.reply_text(suggestion_text, parse_mode='HTML')


def choose_auto_reaction_emoji(message_text: str) -> str:
    """Pick a suitable reaction emoji based on message tone"""
    normalized_text = normalize_auto_learn_text(message_text or "")

    if any(word in normalized_text for word in ["love", "ချစ်", "cute", "ကောင်း", "nice", "great"]):
        return "❤️"
    if any(word in normalized_text for word in ["haha", "lol", "ဟား", "ရီ"]):
        return "😂"
    if any(word in normalized_text for word in ["wow", "omg", "မိုက်", "လန်း", "fire"]):
        return "🔥"
    if any(word in normalized_text for word in ["thanks", "thank", "ကျေးဇူး"]):
        return "🙏"
    if normalized_text.endswith('?') or any(word in normalized_text for word in ["ဘာ", "လား", "how", "what", "why"]):
        return "🤔"

    return random.choice(AUTO_REACTION_EMOJIS)


async def send_message_reaction(context: ContextTypes.DEFAULT_TYPE, chat_id: int, message_id: int, emoji: str) -> bool:
    """Send reaction using Telegram Bot API raw request for compatibility"""
    token = getattr(getattr(context, 'bot', None), 'token', None) or BOT_TOKEN
    if not token or not emoji:
        return False

    payload = {
        'chat_id': chat_id,
        'message_id': message_id,
        'reaction': [{'type': 'emoji', 'emoji': emoji}],
        'is_big': False
    }

    def _request():
        request = urllib.request.Request(
            f"https://api.telegram.org/bot{token}/setMessageReaction",
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
            method='POST'
        )
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.read().decode('utf-8')

    try:
        raw_response = await asyncio.to_thread(_request)
        response_data = json.loads(raw_response)
        return bool(response_data.get('ok'))
    except Exception as e:
        logger.info(f"Reaction skipped: {e}")
        return False


async def auto_react_to_message(update: Update, context: ContextTypes.DEFAULT_TYPE, message_text: str):
    """Automatically react to incoming user messages"""
    if not update.message or not update.effective_user or update.effective_user.is_bot:
        return

    emoji = choose_auto_reaction_emoji(message_text)
    await send_message_reaction(context, update.effective_chat.id, update.message.message_id, emoji)


def choose_smart_auto_reply(message_text: str, first_name: str = "") -> str:
    """Generate smart random auto reply when no filter matches"""
    normalized_text = normalize_auto_learn_text(message_text or "")
    display_name = html.escape(first_name or "friend")

    if not normalized_text:
        replies = SMART_REPLY_LIBRARY['default']
    elif any(word in normalized_text for word in ["hi", "hello", "hey", "မင်္ဂလာ", "နေကောင်း", "ဟိုင်း"]):
        replies = SMART_REPLY_LIBRARY['greeting']
    elif any(word in normalized_text for word in ["thank", "ကျေးဇူး", "thz", "ty"]):
        replies = SMART_REPLY_LIBRARY['thanks']
    elif normalized_text.endswith('?') or any(word in normalized_text for word in ["ဘာ", "ဘယ်", "လား", "how", "what", "why", "when"]):
        replies = SMART_REPLY_LIBRARY['question']
    elif any(word in normalized_text for word in ["love", "nice", "good", "great", "မိုက်", "လန်း", "cute", "တော်"]):
        replies = SMART_REPLY_LIBRARY['positive']
    elif any(word in normalized_text for word in ["sad", "စိတ်ညစ်", "ဝမ်းနည်း", "အဆင်မပြေ", "bad", "tired"]):
        replies = SMART_REPLY_LIBRARY['support']
    else:
        replies = SMART_REPLY_LIBRARY['default']

    return random.choice(replies).format(name=display_name)


async def smart_auto_reply(update: Update, context: ContextTypes.DEFAULT_TYPE, message_text: str) -> bool:
    """Reply with a smart random response when no filter exists"""
    if not update.message or not update.effective_user or update.effective_user.is_bot:
        return False

    chat = update.effective_chat
    cooldown_key = f"{chat.id}:{update.effective_user.id}" if chat else str(update.effective_user.id)
    now_ts = asyncio.get_running_loop().time()
    last_ts = bot_instance.smart_reply_cooldowns.get(cooldown_key, 0)

    if now_ts - last_ts < AUTO_REPLY_COOLDOWN_SECONDS:
        return False

    reply_text = choose_smart_auto_reply(message_text, update.effective_user.first_name or "")
    bot_instance.smart_reply_cooldowns[cooldown_key] = now_ts
    await update.message.reply_text(reply_text)
    return True


def build_html_mention_from_user_id(user_id: int, display_name: str) -> str:
    """Create safe HTML mention using raw user id"""
    safe_name = html.escape((display_name or str(user_id)).strip()[:32])
    return f'<a href="tg://user?id={user_id}">{safe_name}</a>'


async def clone_user_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set one target user for digital clone mode"""
    if not await can_use_group_admin_feature(update, context):
        await update.message.reply_text("⛔️ Admin ပဲ clone command သုံးနိုင်ပါတယ်။")
        return

    target_id = None
    target_name = ""

    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        target_user = update.message.reply_to_message.from_user
        if target_user.is_bot:
            await update.message.reply_text("⛔️ Bot ကို clone လုပ်၍မရပါ။")
            return
        target_id = target_user.id
        target_name = target_user.full_name or target_user.first_name or str(target_user.id)
    elif context.args:
        username_arg = context.args[0].strip().lstrip('@')
        target_id = find_user_id_by_username(username_arg)
        if not target_id:
            await update.message.reply_text(
                (
                    f"⚠️ @{html.escape(username_arg)} ကို cache ထဲမတွေ့ပါ။\n"
                    "💡 သူပြောထားတဲ့ message ကို reply လုပ်ပြီး /cloneuser သုံးပါ။"
                ),
                parse_mode='HTML'
            )
            return
        member_entry = bot_instance.group_members.get(str(update.effective_chat.id), {}).get(str(target_id), {})
        target_name = member_entry.get('name') or username_arg
    else:
        await update.message.reply_text(
            "⚠️ Usage:\n"
            "• user message ကို reply လုပ်ပြီး /cloneuser\n"
            "• /cloneuser @username"
        )
        return

    chat_key = str(update.effective_chat.id)
    bot_instance.clone_chat_state[chat_key] = {
        "enabled": False,
        "clone_user_id": int(target_id),
        "clone_display_name": target_name,
        "set_at": datetime.now().isoformat(timespec='seconds')
    }
    bot_instance.save_clone_chat_state()

    learned_entry = bot_instance.clone_data.get("users", {}).get(str(target_id), {})
    learned_count = int(learned_entry.get("message_count", 0) or 0)
    await update.message.reply_text(
        (
            "🧠 <b>Digital Clone Target Set</b>\n\n"
            f"👤 Target: <b>{html.escape(target_name)}</b>\n"
            f"🆔 ID: <code>{target_id}</code>\n"
            f"📚 Learned messages: <b>{learned_count}</b>\n"
            "⚙️ Next: <code>/clonechat on</code>\n"
            "🛑 Stop: <code>/clonechat off</code>"
        ),
        parse_mode='HTML'
    )


async def clone_chat_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Enable or disable digital clone mode in one chat"""
    if not await can_use_group_admin_feature(update, context):
        await update.message.reply_text("⛔️ Admin ပဲ clone command သုံးနိုင်ပါတယ်။")
        return

    chat_key = str(update.effective_chat.id)
    state = bot_instance.clone_chat_state.get(chat_key, {})

    if not context.args:
        target_name = state.get("clone_display_name") or "မသတ်မှတ်ရသေး"
        status_text = "🟢 ON" if state.get("enabled") else "🔴 OFF"
        await update.message.reply_text(
            (
                "🧠 <b>Digital Clone Status</b>\n\n"
                f"👤 Target: <b>{html.escape(str(target_name))}</b>\n"
                f"📡 Status: {status_text}\n\n"
                "အသုံးပြုရန် - <code>/clonechat on</code> / <code>/clonechat off</code>"
            ),
            parse_mode='HTML'
        )
        return

    action = context.args[0].strip().lower()
    if action not in ('on', 'off'):
        await update.message.reply_text("⚠️ /clonechat on သို့မဟုတ် /clonechat off ကိုသုံးပါ။")
        return

    if action == 'on':
        if not state.get("clone_user_id"):
            await update.message.reply_text("⚠️ အရင် /cloneuser နဲ့ target သတ်မှတ်ပါ။")
            return
        state["enabled"] = True
        bot_instance.clone_chat_state[chat_key] = state
        bot_instance.save_clone_chat_state()
        learned_entry = bot_instance.clone_data.get("users", {}).get(str(state.get("clone_user_id")), {})
        learned_count = int(learned_entry.get("message_count", 0) or 0)
        extra_notice = "\n⚠️ Learn data နည်းသေးလို့ accuracy မပြည့်နိုင်ပါ။" if learned_count < CLONE_MIN_MESSAGES_TO_ACTIVATE else ""
        await update.message.reply_text(
            (
                "🟢 <b>Digital Clone Mode ON</b>\n\n"
                f"🎭 Bot/Assistant က <b>{html.escape(str(state.get('clone_display_name') or 'Unknown'))}</b> လိုပြန်မယ်\n"
                f"👥 Group ထဲမှာ အဲ့လူ ၂ ယောက်ရှိသလိုဖြစ်မယ် 😈{extra_notice}"
            ),
            parse_mode='HTML'
        )
        return

    state["enabled"] = False
    bot_instance.clone_chat_state[chat_key] = state
    bot_instance.save_clone_chat_state()
    await update.message.reply_text(
        "🔴 <b>Digital Clone Mode OFF</b>\n\nပုံမှန် reply mode ကိုပြန်ပြောင်းလိုက်ပါပြီ။",
        parse_mode='HTML'
    )


async def collect_tagall_members(chat_id: int):
    """Collect group members using assistant first, then local tracking fallback"""
    member_map = {}

    if bot_instance.assistant_client:
        try:
            entity = await bot_instance.assistant_client.get_entity(chat_id)
            async for participant in bot_instance.assistant_client.iter_participants(entity):
                if getattr(participant, 'bot', False):
                    continue
                display_name = getattr(participant, 'first_name', None) or getattr(participant, 'username', None) or str(participant.id)
                member_map[int(participant.id)] = display_name
        except Exception as e:
            logger.warning(f"Assistant tagall collection failed: {e}")

    tracked_members = bot_instance.group_members.get(str(chat_id), {})
    if isinstance(tracked_members, dict):
        sorted_tracked = sorted(
            tracked_members.items(),
            key=lambda item: item[1].get('last_seen', ''),
            reverse=True
        )
        for user_id_text, info in sorted_tracked:
            try:
                user_id = int(user_id_text)
            except ValueError:
                continue

            if user_id in member_map:
                continue

            display_name = info.get('name') or (f"@{info.get('username')}" if info.get('username') else str(user_id))
            member_map[user_id] = display_name

    return list(member_map.items())


def build_tagall_chunks(member_items, max_users_per_message: int = 25, max_text_length: int = 3500):
    """Split large mention lists into Telegram-safe chunks"""
    chunks = []
    current_mentions = []
    current_length = 0

    for user_id, display_name in member_items:
        mention_text = build_html_mention_from_user_id(user_id, display_name)
        mention_length = len(mention_text) + 1

        if current_mentions and (len(current_mentions) >= max_users_per_message or current_length + mention_length > max_text_length):
            chunks.append(' '.join(current_mentions))
            current_mentions = [mention_text]
            current_length = len(mention_text)
        else:
            current_mentions.append(mention_text)
            current_length += mention_length

    if current_mentions:
        chunks.append(' '.join(current_mentions))

    return chunks


async def tag_all_members(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mention all group members (admin only)"""
    if not await can_use_group_admin_feature(update, context):
        await update.message.reply_text("⛔️ ဒီ command ကို admin တွေသာ သုံးနိုင်ပါတယ်။")
        return

    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    chat_id = update.effective_chat.id
    extra_text = ' '.join(context.args).strip()

    try:
        member_items = await collect_tagall_members(chat_id)
        member_items = [(user_id, name) for user_id, name in member_items if user_id != context.bot.id]

        if not member_items:
            await update.message.reply_text(
                "⚠️ Mention လုပ်ဖို့ member list မရသေးပါ။\n"
                "💡 Assistant account ကို group ထဲ join ထားပါ သို့မဟုတ် members တွေ chat ထဲ active ဖြစ်လာတဲ့အခါ ပြန်စမ်းပါ။"
            )
            return

        mention_chunks = build_tagall_chunks(member_items)
        total_chunks = len(mention_chunks)
        total_members = len(member_items)

        for index, chunk in enumerate(mention_chunks, start=1):
            prefix = f"📢 <b>TAG ALL</b> ({index}/{total_chunks})\n👥 <b>Total Members:</b> {total_members}"
            if extra_text and index == 1:
                prefix += f"\n💬 <b>Message:</b> {html.escape(extra_text)}"

            await context.bot.send_message(
                chat_id=chat_id,
                text=f"{prefix}\n\n{chunk}",
                parse_mode='HTML',
                reply_to_message_id=update.message.message_id if index == 1 else None,
                disable_web_page_preview=True
            )
            await asyncio.sleep(0.4)

    except Exception as e:
        logger.error(f"Tag all error: {e}")
        await update.message.reply_text(f"❌ Tag all မအောင်မြင်ပါ: {str(e)}")

def extract_welcome_media_data(message, text_override=""):
    """Extract photo/video data for welcome/bye messages"""
    if not message:
        return None

    caption_text = text_override if text_override != "" else (message.caption or "")

    if message.photo:
        return {
            "type": "photo",
            "file_id": message.photo[-1].file_id,
            "text": caption_text
        }

    if message.video:
        return {
            "type": "video",
            "file_id": message.video.file_id,
            "text": caption_text
        }

    return None


WELCOME_VIP_TEMPLATE = """╔═══════ 𝙒𝙀𝙇𝘾𝙊𝙈𝙀 𝙑𝙄𝙋 ═══════╗
✨ Hello {mention}
🌍 Group: {group}
💬   {text}
━━━━━━━━━━━━━━━━━━
🚀 Status : APPROVED ✔
💬 Message: Enjoy your stay!
╚══════════════════════╝"""

GOODBYE_VIP_TEMPLATE = """╔═══════ 𝙂𝙊𝙊𝘿𝘽𝙔𝙀 𝙑𝙄𝙋 ═══════╗
👤 Bye {mention}
🌍 From: {group}
💬    {text}
━━━━━━━━━━━━━━━━━━
💔 Status : EXITED ✖
👋 Come back soon!
╚══════════════════════╝"""


def get_group_welcome_settings(chat_id):
    """Get or initialize welcome settings for a group"""
    chat_id = str(chat_id)
    if chat_id not in bot_instance.welcome_settings:
        bot_instance.welcome_settings[chat_id] = {
            "enabled": True,
            "welcome": None,
            "bye": None
        }
    return bot_instance.welcome_settings[chat_id]


def build_html_mention(user):
    """Build HTML mention for a Telegram user"""
    if not user:
        return "User"

    display_name = html.escape(user.full_name or user.first_name or "User")
    return f'<a href="tg://user?id={user.id}">{display_name}</a>'


def build_group_name(chat):
    """Build safe group display name"""
    if not chat:
        return "This Group"

    return html.escape(getattr(chat, 'title', None) or getattr(chat, 'full_name', None) or "This Group")


def render_member_template(template_text, user, chat=None, custom_text=""):
    """Render welcome/bye template with clickable mention, group name and custom text"""
    if not template_text:
        return ""

    safe_text = html.escape(template_text)
    mention_text = build_html_mention(user)
    group_text = build_group_name(chat)
    custom_value = html.escape(custom_text or "")

    safe_text = (
        safe_text
        .replace("{name}", mention_text)
        .replace("{mention}", mention_text)
        .replace("{group}", group_text)
        .replace("{text}", custom_value)
    )
    safe_text = re.sub(r'(?<!\w)name(?!\w)', mention_text, safe_text, flags=re.IGNORECASE)
    safe_text = re.sub(r'(?<!\w)group(?!\w)', group_text, safe_text, flags=re.IGNORECASE)
    safe_text = re.sub(r'(?<!\w)text(?!\w)', custom_value, safe_text, flags=re.IGNORECASE)
    return safe_text


async def send_group_welcome_message(message, user, message_data):
    """Send configured welcome/bye text or media"""
    if not message_data:
        return False

    message_type = message_data.get("type", "text") if isinstance(message_data, dict) else "text"

    if isinstance(message_data, dict):
        template_text = message_data.get("template") or message_data.get("text", "")
        custom_text = message_data.get("text", "") if message_data.get("template") else ""
    else:
        template_text = str(message_data)
        custom_text = ""

    rendered_text = render_member_template(template_text, user, getattr(message, 'chat', None), custom_text)

    if message_type == "photo" and isinstance(message_data, dict) and message_data.get("file_id"):
        await message.reply_photo(
            message_data["file_id"],
            caption=rendered_text or None,
            parse_mode='HTML'
        )
        return True

    if message_type == "video" and isinstance(message_data, dict) and message_data.get("file_id"):
        await message.reply_video(
            message_data["file_id"],
            caption=rendered_text or None,
            parse_mode='HTML'
        )
        return True

    await message.reply_text(rendered_text or build_html_mention(user), parse_mode='HTML')
    return True


def get_filter_preview(filter_data):
    """Create a readable filter preview"""
    filter_type = get_filter_type(filter_data)
    if filter_type == "text":
        return get_filter_text(filter_data)
    if filter_type == "sticker":
        return "[Sticker Reply]"
    if filter_type == "photo":
        caption = filter_data.get("caption", "") if isinstance(filter_data, dict) else ""
        return f"[Photo Reply] {caption}".strip()
    if filter_type == "video":
        caption = filter_data.get("caption", "") if isinstance(filter_data, dict) else ""
        return f"[Video Reply] {caption}".strip()
    return "[Unknown Reply]"


def extract_media_filter_data(message):
    """Extract supported media info from replied message"""
    if not message:
        return None

    if message.sticker:
        return {
            "type": "sticker",
            "file_id": message.sticker.file_id
        }

    if message.photo:
        return {
            "type": "photo",
            "file_id": message.photo[-1].file_id,
            "caption": message.caption or ""
        }

    if message.video:
        return {
            "type": "video",
            "file_id": message.video.file_id,
            "caption": message.caption or ""
        }

    return None


async def send_filter_reply(message, filter_data):
    """Send filter response for text or media filters"""
    filter_type = get_filter_type(filter_data)

    if filter_type == "text":
        await message.reply_text(get_filter_text(filter_data))
        return True

    if not isinstance(filter_data, dict):
        return False

    file_id = filter_data.get("file_id")
    caption = filter_data.get("caption") or None

    if not file_id:
        return False

    if filter_type == "sticker":
        await message.reply_sticker(file_id)
        return True

    if filter_type == "photo":
        await message.reply_photo(file_id, caption=caption)
        return True

    if filter_type == "video":
        await message.reply_video(file_id, caption=caption)
        return True

    return False


async def send_assistant_filter_reply(event, filter_data):
    """Assistant can safely reply to text filters only"""
    filter_type = get_filter_type(filter_data)
    if filter_type != "text":
        logger.info(f"Assistant skipped non-text filter reply: {filter_type}")
        return False

    await event.reply(get_filter_text(filter_data))
    return True


# ============= DATABASE CHANNEL FUNCTIONS =============

async def backup_to_channel(context: ContextTypes.DEFAULT_TYPE):
    """Backup all data files to the database channel"""
    try:
        bot = resolve_bot_client(context)
        save_group_activity_if_needed(force=True)
        backup_files = [
            FILTERS_FILE,
            ADMINS_FILE,
            DEVS_FILE,
            BOT_STATE_FILE,
            BOT_ACTIVE_GROUPS_FILE,
            MESSAGES_FILE,
            SPAM_STATE_FILE,
            HIDDEN_USERS_FILE,
            ASSISTANT_SESSION_FILE,
            DELETE_KEYWORDS_FILE,
            WELCOME_SETTINGS_FILE,
            AUTO_LEARN_FILE,
            CHAT_PATTERN_MEMORY_FILE,
            GROUP_MEMBERS_FILE,
            GROUP_ACTIVITY_FILE,
            GROUP_REPORT_SETTINGS_FILE,
            GLOBAL_BANS_FILE,
            GLOBAL_MUTES_FILE,
            DELETED_MESSAGES_FILE
        ]
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"bot_backup_{timestamp}.zip"
        
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for file_path in backup_files:
                if os.path.exists(file_path):
                    zip_file.write(file_path, os.path.basename(file_path))
        
        zip_buffer.seek(0)
        
        caption = f"🔄 **Bot Database Backup**\n📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n✅ All bot data backed up successfully!"
        
        message = await bot.send_document(
            chat_id=DATABASE_CHANNEL,
            document=zip_buffer,
            filename=zip_filename,
            caption=caption,
            parse_mode='Markdown'
        )
        
        # Delete old backup if exists
        if 'latest_backup' in bot_instance.backup_message_ids:
            try:
                old_message_id = bot_instance.backup_message_ids['latest_backup']['message_id']
                await bot.delete_message(
                    chat_id=DATABASE_CHANNEL,
                    message_id=old_message_id
                )
                logger.info(f"🗑 Deleted old backup message: {old_message_id}")
            except Exception as e:
                logger.warning(f"⚠️ Could not delete old backup: {e}")
        
        bot_instance.backup_message_ids['latest_backup'] = {
            'message_id': message.message_id,
            'timestamp': timestamp,
            'filename': zip_filename
        }
        bot_instance.save_backup_message_ids()
        
        logger.info(f"✅ Backup completed successfully to {DATABASE_CHANNEL}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Backup error: {e}")
        return False

async def restore_from_channel(context: ContextTypes.DEFAULT_TYPE):
    """Restore data from the latest backup in database channel by scanning for newest zip file"""
    try:
        bot = resolve_bot_client(context)
        # First, check if we have latest_backup info
        if 'latest_backup' in bot_instance.backup_message_ids:
            try:
                backup_info = bot_instance.backup_message_ids['latest_backup']
                message_id = backup_info['message_id']
                
                # Try to get the file directly
                channel_id = DATABASE_CHANNEL
                
                # Use forward to get the message
                forwarded = await bot.forward_message(
                    chat_id=OWNER_ID,
                    from_chat_id=channel_id,
                    message_id=message_id
                )
                
                file = await forwarded.document.get_file()
                file_bytes = await file.download_as_bytearray()
                
                # Delete the forwarded message
                await forwarded.delete()
                
                with zipfile.ZipFile(io.BytesIO(file_bytes), 'r') as zip_file:
                    zip_file.extractall('.')
                
                bot_instance.filters = bot_instance.load_filters()
                bot_instance.admins = bot_instance.load_admins()
                bot_instance.devs = bot_instance.load_devs()
                bot_instance.bot_active = bot_instance.load_bot_state()
                bot_instance.bot_active_groups = bot_instance.load_bot_active_groups()
                bot_instance.messages = bot_instance.load_messages()
                bot_instance.spam_state = bot_instance.load_spam_state()
                bot_instance.hidden_users = bot_instance.load_hidden_users()
                bot_instance.assistant_session = bot_instance.load_assistant_session()
                bot_instance.global_bans = bot_instance.load_global_bans()
                bot_instance.global_mutes = bot_instance.load_global_mutes()
                bot_instance.delete_keywords = bot_instance.load_delete_keywords()
                bot_instance.welcome_settings = bot_instance.load_welcome_settings()
                bot_instance.group_members = bot_instance.load_group_members()
                bot_instance.deleted_message_store = bot_instance.load_deleted_message_store()
                bot_instance.group_activity = load_group_activity_data()
                bot_instance.group_report_settings = load_group_report_settings_data()
                
                logger.info(f"✅ Data restored successfully from backup: {backup_info['filename']}")
                return True
                
            except Exception as e:
                logger.warning(f"⚠️ Could not restore from saved backup info: {e}")
                logger.info("🔍 Trying to scan channel for latest backup...")
        
        # If no saved backup or failed, scan manually
        # Since we can't easily scan the channel with python-telegram-bot,
        # we'll just log that no backup was found
        logger.info("⚠️ No backup information available")
        logger.info("💡 Use /backup command to create first backup")
        return False
        
    except Exception as e:
        logger.error(f"❌ Restore error: {e}")
        return False

async def auto_backup_task(context: ContextTypes.DEFAULT_TYPE):
    """Auto backup every 6 hours"""
    while True:
        await backup_to_channel(context)
        await asyncio.sleep(6 * 60 * 60)

# ============= COMMAND HANDLERS =============

def is_group_chat(update: Update) -> bool:
    """Check if message is from a group chat"""
    return update.effective_chat.type in [Chat.GROUP, Chat.SUPERGROUP]


async def can_manage_group_welcome(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Allow bot owner/dev/global admins and current group admins to manage welcome/bye settings"""
    user = update.effective_user
    chat = update.effective_chat

    if not user or not chat:
        return False

    if bot_instance.is_admin(user.id):
        return True

    if not is_group_chat(update):
        return False

    try:
        member = await context.bot.get_chat_member(chat.id, user.id)
        return member.status in ('administrator', 'creator')
    except Exception as e:
        logger.error(f"Welcome permission check error: {e}")
        return False


def build_message_link(chat, message_id):
    """Create Telegram message link when possible"""
    if not chat or not message_id:
        return None

    username = getattr(chat, 'username', None)
    if username:
        return f"https://t.me/{username}/{message_id}"

    chat_id = str(chat.id)
    if chat.type == Chat.SUPERGROUP and chat_id.startswith('-100'):
        return f"https://t.me/c/{chat_id[4:]}/{message_id}"

    return None


def format_user_html(user):
    """Create safe HTML mention text for a user"""
    if not user:
        return "Unknown"
    display_name = getattr(user, 'full_name', None) or user.first_name or f"User {user.id}"
    return f'<a href="tg://user?id={user.id}">{html.escape(display_name)}</a>'


def format_recall_memory_box(user_name: str, message_text: str) -> str:
    """Render deleted message in the requested recall box style"""
    title = "HACKED MEMORY NODE"
    safe_name = re.sub(r'\s+', ' ', (user_name or 'Unknown')).strip()[:24] or 'Unknown'
    safe_text = (message_text or '').replace('\r\n', '\n').replace('\r', '\n').strip()
    safe_text = safe_text or '[Empty message]'

    base_lines = [
        f"USER   : {safe_name}",
        "STATUS : ACTIVE",
        "DATA   : LOADED"
    ]
    inner_width = max(28, len(title) + 2, *(len(line) for line in base_lines))

    wrapped_lines = []
    for raw_line in safe_text.split('\n'):
        chunks = textwrap.wrap(raw_line, width=inner_width, replace_whitespace=False, drop_whitespace=False)
        wrapped_lines.extend(chunks or [''])

    top = "╔" + "═" * (inner_width + 2) + "╗"
    divider = "╠" + "═" * (inner_width + 2) + "╣"
    bottom = "╚" + "═" * (inner_width + 2) + "╝"

    box_lines = [
        top,
        f"║ {title.center(inner_width)} ║",
        divider,
        *(f"║ {line.ljust(inner_width)} ║" for line in base_lines),
        divider,
        *(f"║ {line.ljust(inner_width)} ║" for line in wrapped_lines),
        bottom
    ]
    return '\n'.join(box_lines)


def cache_message_for_recall(update: Update):
    """Save visible text messages so deleted text can be recalled later"""
    message = update.effective_message
    chat = update.effective_chat
    user = update.effective_user

    if not message or not chat or not user or getattr(user, 'is_bot', False):
        return

    message_text = (message.text or message.caption or '').strip()
    if not message_text:
        return

    user_name = getattr(user, 'full_name', None) or getattr(user, 'first_name', None) or getattr(user, 'username', None) or str(user.id)
    bot_instance.store_deleted_message_snapshot(
        chat_id=chat.id,
        user_id=user.id,
        user_name=user_name,
        message_id=message.message_id,
        text=message_text,
        username=getattr(user, 'username', None),
        chat_title=getattr(chat, 'title', None) or getattr(chat, 'full_name', None) or str(chat.id)
    )


async def recall_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recall the latest deleted message for the requesting user or replied target"""
    if not update.effective_chat or not update.effective_user or not update.effective_message:
        return

    target_user = update.effective_user
    replied = update.effective_message.reply_to_message
    if replied and replied.from_user and bot_instance.is_admin(update.effective_user.id):
        target_user = replied.from_user

    recalled = bot_instance.get_latest_deleted_message(update.effective_chat.id, target_user.id)
    if not recalled:
        extra = ""
        if is_group_chat(update) and not bot_instance.assistant_client:
            extra = "\n\n💡 User delete event တွေကို အပြည့်ဖမ်းချင်ရင် assistant account ကို group ထဲချိတ်ထားပါ။"
        await update.effective_message.reply_text(
            "⚠️ ပြန်ယူလို့ရမယ့် deleted message မတွေ့ပါ။" + extra
        )
        return

    rendered_box = format_recall_memory_box(
        recalled.get('user_name') or getattr(target_user, 'full_name', None) or target_user.first_name,
        recalled.get('text') or ''
    )
    await update.effective_message.reply_text(f"<pre>{html.escape(rendered_box)}</pre>", parse_mode='HTML')


def get_message_preview(message):
    """Extract a readable message preview for reports"""
    if not message:
        return "No message content"

    preview = (message.text or message.caption or "").strip()
    if preview:
        return preview[:MAX_REPORT_MESSAGE_LENGTH]

    media_parts = []
    if message.photo:
        media_parts.append('[Photo]')
    if message.video:
        media_parts.append('[Video]')
    if message.animation:
        media_parts.append('[Animation]')
    if message.voice:
        media_parts.append('[Voice]')
    if message.audio:
        media_parts.append('[Audio]')
    if message.document:
        filename = getattr(message.document, 'file_name', None)
        media_parts.append(f"[Document: {filename}]" if filename else '[Document]')
    if message.sticker:
        emoji = getattr(message.sticker, 'emoji', '') or ''
        media_parts.append(f"[Sticker {emoji}]".strip())
    if message.contact:
        media_parts.append('[Contact]')
    if message.location:
        media_parts.append('[Location]')
    if message.poll:
        media_parts.append(f"[Poll: {message.poll.question}]")

    if not media_parts:
        media_parts.append('[Unsupported or empty message]')

    return ' '.join(media_parts)[:MAX_REPORT_MESSAGE_LENGTH]


def get_notify_recipient_ids():
    """Collect unique owner/dev/admin recipient ids"""
    ordered = []
    for user_id in [OWNER_ID] + sorted(bot_instance.devs) + sorted(bot_instance.admins):
        if user_id not in ordered:
            ordered.append(user_id)
    return ordered


def normalize_username_key(username: str) -> str:
    """Normalize username text for cache lookups"""
    return (username or '').strip().lstrip('@').lower()


def get_all_known_group_ids():
    """Collect every known group id tracked by the bot"""
    group_ids = set()
    containers = [
        getattr(bot_instance, 'bot_active_groups', {}),
        getattr(bot_instance, 'hidden_users', {}),
        getattr(bot_instance, 'group_members', {}),
        getattr(bot_instance, 'group_activity', {}),
        getattr(bot_instance, 'group_report_settings', {}),
        getattr(bot_instance, 'welcome_settings', {})
    ]

    for container in containers:
        if not isinstance(container, dict):
            continue
        for key in container.keys():
            try:
                group_ids.add(int(key))
            except (TypeError, ValueError):
                continue

    return sorted(group_ids)


def find_user_id_by_username(username: str):
    """Resolve username from cache or tracked group members"""
    normalized = normalize_username_key(username)
    if not normalized:
        return None

    cached = bot_instance.username_cache.get(normalized)
    if cached:
        return cached

    for members in bot_instance.group_members.values():
        if not isinstance(members, dict):
            continue

        for user_id_text, info in members.items():
            if not isinstance(info, dict):
                continue
            if normalize_username_key(info.get('username')) == normalized:
                try:
                    resolved_id = int(user_id_text)
                except (TypeError, ValueError):
                    continue
                bot_instance.username_cache[normalized] = resolved_id
                return resolved_id

    return None


def build_global_target_label(target_info):
    """Build readable target text"""
    username = target_info.get('username')
    if username:
        if not str(username).startswith('@'):
            username = f'@{username}'
        return f"{target_info.get('name') or username} ({username})"
    return f"{target_info.get('name') or 'User'} (ID: {target_info['id']})"


def make_global_action_entry(target_info, actor):
    """Create stored metadata for global moderation actions"""
    actor_name = getattr(actor, 'full_name', None) or getattr(actor, 'first_name', None) or str(getattr(actor, 'id', 'unknown'))
    return {
        'user_id': target_info['id'],
        'name': target_info.get('name') or f"User {target_info['id']}",
        'username': normalize_username_key(target_info.get('username')),
        'set_by': getattr(actor, 'id', None),
        'set_by_name': actor_name,
        'updated_at': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')
    }


def should_send_global_notice(chat_id: int, user_id: int, action: str) -> bool:
    """Throttle repeated mute/ban notice spam in the same group"""
    key = f"{action}:{chat_id}:{user_id}"
    now_ts = datetime.utcnow().timestamp()
    last_ts = bot_instance.global_restriction_notice_cache.get(key, 0)
    if now_ts - last_ts < GLOBAL_RESTRICTION_NOTICE_COOLDOWN:
        return False
    bot_instance.global_restriction_notice_cache[key] = now_ts
    return True


async def get_chat_title_safe(context: ContextTypes.DEFAULT_TYPE, chat_id: int) -> str:
    """Fetch group title safely"""
    try:
        chat = await context.bot.get_chat(chat_id)
        return getattr(chat, 'title', None) or getattr(chat, 'full_name', None) or f"Group {chat_id}"
    except Exception:
        return f"Group {chat_id}"


async def resolve_target_user_reference(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Resolve target user by reply, id or username"""
    replied_message = update.message.reply_to_message if update.message else None

    if replied_message and replied_message.from_user and (not context.args or context.args[0].lower() == 'reply'):
        user = replied_message.from_user
        bot_instance.update_username_cache(user)
        return {
            'id': user.id,
            'username': user.username,
            'name': getattr(user, 'full_name', None) or user.first_name or f"User {user.id}"
        }

    if not context.args:
        raise ValueError('အသုံးပြုပုံ: reply / user_id / @username')

    target = context.args[0].strip()
    if target.lower() == 'reply':
        if replied_message and replied_message.from_user:
            user = replied_message.from_user
            bot_instance.update_username_cache(user)
            return {
                'id': user.id,
                'username': user.username,
                'name': getattr(user, 'full_name', None) or user.first_name or f"User {user.id}"
            }
        raise ValueError('Reply target မတွေ့ပါ။ Message ကို reply လုပ်ပြီး ထပ်သုံးပါ။')

    if target.startswith('@'):
        resolved_id = find_user_id_by_username(target)
        if not resolved_id:
            raise ValueError('Username ကို cache ထဲမှာ မတွေ့ပါ။ Reply သို့မဟုတ် user id နဲ့ သုံးပါ။')
        return {
            'id': resolved_id,
            'username': target.lstrip('@'),
            'name': target
        }

    try:
        resolved_id = int(target)
    except ValueError:
        raise ValueError('user_id, @username သို့မဟုတ် reply နဲ့သာ သုံးနိုင်ပါတယ်။')

    return {
        'id': resolved_id,
        'username': None,
        'name': f"User {resolved_id}"
    }


async def send_global_action_notice(context: ContextTypes.DEFAULT_TYPE, group_id: int, text: str):
    """Send one notice message to a group without breaking the whole flow"""
    try:
        await context.bot.send_message(chat_id=group_id, text=text)
        return True
    except Exception as e:
        logger.error(f"Global action notice failed for {group_id}: {e}")
        return False


async def notify_all_groups_about_action(context: ContextTypes.DEFAULT_TYPE, text: str, concurrency: int = 8):
    """Broadcast moderation notice to every known group quickly"""
    group_ids = get_all_known_group_ids()
    if not group_ids:
        return []

    semaphore = asyncio.Semaphore(concurrency)

    async def worker(group_id):
        async with semaphore:
            ok = await send_global_action_notice(context, group_id, text)
            group_name = await get_chat_title_safe(context, group_id)
            return {'group_id': group_id, 'group_name': group_name, 'ok': ok}

    return await asyncio.gather(*(worker(group_id) for group_id in group_ids))


async def enforce_global_restrictions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete or ban globally moderated users before other handlers run"""
    message = update.effective_message
    user = update.effective_user
    chat = update.effective_chat

    if not message or not user or not chat or not is_group_chat(update):
        return
    if user.is_bot:
        return

    bot_instance.update_username_cache(user)
    user_key = str(user.id)

    if user_key in bot_instance.global_bans:
        try:
            await context.bot.ban_chat_member(chat_id=chat.id, user_id=user.id)
        except Exception as e:
            logger.error(f"Global ban enforce error in {chat.id}: {e}")

        cache_message_for_recall(update)
        try:
            await message.delete()
            bot_instance.mark_message_deleted(chat.id, message.message_id)
        except Exception as e:
            logger.error(f"Failed to delete globally banned user message: {e}")

        if should_send_global_notice(chat.id, user.id, 'gban'):
            await send_global_action_notice(
                context,
                chat.id,
                f"🚫 Globally banned user detected and removed.\n👤 User: {getattr(user, 'full_name', None) or user.first_name or user.id}\n🆔 ID: {user.id}"
            )
        raise ApplicationHandlerStop

    if user_key in bot_instance.global_mutes:
        cache_message_for_recall(update)
        try:
            await message.delete()
            bot_instance.mark_message_deleted(chat.id, message.message_id)
        except Exception as e:
            logger.error(f"Failed to delete globally muted user message: {e}")

        if should_send_global_notice(chat.id, user.id, 'gmute'):
            await send_global_action_notice(
                context,
                chat.id,
                f"🔇 Globally muted user message deleted.\n👤 User: {getattr(user, 'full_name', None) or user.first_name or user.id}\n🆔 ID: {user.id}"
            )
        raise ApplicationHandlerStop


async def is_group_admin_user(context: ContextTypes.DEFAULT_TYPE, chat_id: int, user_id: int) -> bool:
    """Check whether a user is creator/admin in the current group"""
    try:
        member = await context.bot.get_chat_member(chat_id, user_id)
        return member.status in ('administrator', 'creator')
    except Exception as e:
        logger.error(f"Group admin check error: {e}")
        return False


async def can_use_group_admin_feature(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Allow bot sudo users and real group admins to use moderation helpers"""
    user = update.effective_user
    chat = update.effective_chat

    if not user:
        return False
    if bot_instance.is_admin(user.id):
        return True
    if not chat or chat.type not in [Chat.GROUP, Chat.SUPERGROUP]:
        return False

    return await is_group_admin_user(context, chat.id, user.id)


async def get_target_status_text(context: ContextTypes.DEFAULT_TYPE, chat_id: int, user_id: int) -> str:
    """Return human readable group status for target user"""
    status_map = {
        'creator': 'Group Owner',
        'administrator': 'Group Admin',
        'member': 'Member',
        'restricted': 'Restricted',
        'left': 'Left',
        'kicked': 'Banned'
    }

    try:
        member = await context.bot.get_chat_member(chat_id, user_id)
        return status_map.get(member.status, member.status.title())
    except Exception:
        return 'Unknown'


async def is_protected_target(context: ContextTypes.DEFAULT_TYPE, chat_id: int, user_id: int) -> bool:
    """Prevent moderation actions against protected users"""
    if user_id == OWNER_ID or user_id in bot_instance.admins or user_id in bot_instance.devs:
        return True

    me = await context.bot.get_me()
    if user_id == me.id:
        return True

    return await is_group_admin_user(context, chat_id, user_id)


async def info_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Reply + /info to inspect a member and show moderation buttons"""
    if not await can_use_group_admin_feature(update, context):
        await update.message.reply_text("⛔️ ဒီ command ကို admin တွေသာ သုံးနိုင်ပါတယ်။")
        return

    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    replied_message = update.message.reply_to_message
    if not replied_message or not replied_message.from_user:
        await update.message.reply_text("⚠️ User message ကို reply လုပ်ပြီး /info သုံးပါ။")
        return

    target_user = replied_message.from_user
    target_status = await get_target_status_text(context, update.effective_chat.id, target_user.id)
    username_text = f"@{target_user.username}" if target_user.username else 'No username'
    premium_text = 'Yes' if getattr(target_user, 'is_premium', False) else 'No'
    bot_text = 'Yes' if target_user.is_bot else 'No'
    language_text = getattr(target_user, 'language_code', None) or 'Unknown'

    info_text = (
        "ℹ️ <b>User Info</b>\n\n"
        f"👤 <b>Name:</b> {format_user_html(target_user)}\n"
        f"🆔 <b>User ID:</b> <code>{target_user.id}</code>\n"
        f"📝 <b>Username:</b> {html.escape(username_text)}\n"
        f"💎 <b>Premium:</b> {premium_text}\n"
        f"🤖 <b>Bot Account:</b> {bot_text}\n"
        f"📌 <b>Group Status:</b> {html.escape(target_status)}\n"
        f"🌐 <b>Language:</b> {html.escape(language_text)}\n"
        f"💬 <b>Message Preview:</b> <code>{html.escape(get_message_preview(replied_message))}</code>"
    )

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton('Kick', callback_data=f"mod:kick:{update.effective_chat.id}:{target_user.id}"),
            InlineKeyboardButton('Ban', callback_data=f"mod:ban:{update.effective_chat.id}:{target_user.id}"),
            InlineKeyboardButton('Cancel', callback_data=f"mod:cancel:{update.effective_chat.id}:{target_user.id}")
        ]
    ])

    await update.message.reply_text(info_text, parse_mode='HTML', reply_markup=keyboard, disable_web_page_preview=True)


async def handle_moderation_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Process Kick/Ban/Cancel moderation buttons"""
    query = update.callback_query
    if not query or not query.data:
        return

    await query.answer()

    try:
        _, action, chat_id_text, user_id_text = query.data.split(':', 3)
        chat_id = int(chat_id_text)
        target_user_id = int(user_id_text)
    except ValueError:
        await query.edit_message_text("❌ Invalid moderation data.")
        return

    if not (bot_instance.is_admin(query.from_user.id) or await is_group_admin_user(context, chat_id, query.from_user.id)):
        await query.answer("ဒီ action ကို admin တွေသာ အသုံးပြုနိုင်ပါတယ်။", show_alert=True)
        return

    if action == 'cancel':
        await query.edit_message_text(
            f"🚫 Moderation action cancelled.\n\n👤 Target ID: <code>{target_user_id}</code>",
            parse_mode='HTML'
        )
        return

    try:
        if await is_protected_target(context, chat_id, target_user_id):
            await query.answer("Protected user ကို action မလုပ်နိုင်ပါ။", show_alert=True)
            return

        if action == 'kick':
            await context.bot.ban_chat_member(chat_id=chat_id, user_id=target_user_id)
            await context.bot.unban_chat_member(chat_id=chat_id, user_id=target_user_id)
            result_text = '✅ User ကို Kick လုပ်ပြီးပါပြီ။'
        elif action == 'ban':
            await context.bot.ban_chat_member(chat_id=chat_id, user_id=target_user_id)
            result_text = '✅ User ကို Ban လုပ်ပြီးပါပြီ။'
        else:
            await query.edit_message_text('❌ Unknown moderation action.')
            return

        moderator_name = getattr(query.from_user, 'full_name', None) or query.from_user.first_name or str(query.from_user.id)
        await query.edit_message_text(
            f"{result_text}\n\n🆔 Target: <code>{target_user_id}</code>\n👮 Action by: {html.escape(moderator_name)}",
            parse_mode='HTML'
        )
    except Exception as e:
        logger.error(f"Moderation callback error: {e}")
        await query.answer(f"Action failed: {str(e)[:120]}", show_alert=True)


async def track_group_activity_event(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Track group activity for automatic daily and weekly summaries"""
    message = update.effective_message
    user = update.effective_user
    chat = update.effective_chat

    if not message or not user or not chat or not is_group_chat(update):
        return
    if user.is_bot:
        return

    bot_instance.remember_group_member(chat.id, user)
    ensure_group_report_settings(chat.id)

    if message.new_chat_members or message.left_chat_member:
        return
    if getattr(message, 'group_chat_created', False) or getattr(message, 'supergroup_chat_created', False) or getattr(message, 'channel_chat_created', False):
        return

    raw_text = (message.text or message.caption or '').strip()
    if raw_text.startswith('/'):
        return

    record_group_message(chat.id, user, getattr(chat, 'title', None) or getattr(chat, 'full_name', None) or '')


async def report_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Reply + /report to alert admins about abusive or spam messages"""
    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    replied_message = update.message.reply_to_message
    if not replied_message or not replied_message.from_user:
        await update.message.reply_text("⚠️ Report လုပ်မယ့် message ကို reply လုပ်ပြီး /report သုံးပါ။")
        return

    reporter = update.effective_user
    chat = update.effective_chat
    cooldown_key = f"{chat.id}:{reporter.id}"
    now_ts = datetime.utcnow().timestamp()
    last_ts = float(report_cooldowns.get(cooldown_key, 0))
    elapsed = now_ts - last_ts

    if elapsed < REPORT_COOLDOWN_SECONDS:
        remaining = max(1, int(REPORT_COOLDOWN_SECONDS - elapsed))
        await update.message.reply_text(
            f"⏳ ကျေးဇူးပြုပြီး {remaining} စက္ကန့်စောင့်ပြီးမှ ထပ်မံ report လုပ်ပါ။"
        )
        return

    target_user = replied_message.from_user
    target_username = f"@{target_user.username}" if target_user.username else 'No username'
    reporter_username = f"@{reporter.username}" if reporter.username else 'No username'
    message_link = build_message_link(chat, replied_message.message_id)
    report_reason = ' '.join(context.args).strip()
    target_premium = 'Yes' if getattr(target_user, 'is_premium', False) else 'No'
    message_preview = html.escape(get_message_preview(replied_message))

    report_text = (
        "🚨 <b>New Group Report</b>\n\n"
        f"🏷 <b>Group:</b> {html.escape(chat.title or 'Unknown Group')}\n"
        f"🆔 <b>Group ID:</b> <code>{chat.id}</code>\n\n"
        f"🙋 <b>Reporter:</b> {format_user_html(reporter)}\n"
        f"🆔 <b>Reporter ID:</b> <code>{reporter.id}</code>\n"
        f"📝 <b>Reporter Username:</b> {html.escape(reporter_username)}\n\n"
        f"🎯 <b>Reported User:</b> {format_user_html(target_user)}\n"
        f"🆔 <b>Reported User ID:</b> <code>{target_user.id}</code>\n"
        f"📝 <b>Reported Username:</b> {html.escape(target_username)}\n"
        f"💎 <b>Premium:</b> {target_premium}\n\n"
        f"💬 <b>Message Content:</b> <code>{message_preview}</code>\n"
    )

    if report_reason:
        report_text += f"📝 <b>Reason:</b> <code>{html.escape(report_reason[:200])}</code>\n"

    if message_link:
        report_text += f"🔗 <b>Message Link:</b> <a href=\"{message_link}\">Open Message</a>\n"
    else:
        report_text += "🔗 <b>Message Link:</b> Not available for this chat\n"

    recipients = get_notify_recipient_ids()
    success_count = 0

    for recipient_id in recipients:
        try:
            await context.bot.send_message(
                chat_id=recipient_id,
                text=report_text,
                parse_mode='HTML',
                disable_web_page_preview=True
            )

            try:
                await context.bot.forward_message(
                    chat_id=recipient_id,
                    from_chat_id=chat.id,
                    message_id=replied_message.message_id
                )
            except Exception:
                try:
                    await context.bot.copy_message(
                        chat_id=recipient_id,
                        from_chat_id=chat.id,
                        message_id=replied_message.message_id
                    )
                except Exception as forward_error:
                    logger.error(f"Report forward error to {recipient_id}: {forward_error}")

            success_count += 1
        except Exception as send_error:
            logger.error(f"Report notify error to {recipient_id}: {send_error}")

    if success_count == 0:
        await update.message.reply_text("❌ Report ကို admin ဆီမပို့နိုင်သေးပါ။ Bot ကို admin/dev/owner chat မှာ start ပြုလုပ်ထားကြောင်းစစ်ပါ။")
        return

    report_cooldowns[cooldown_key] = now_ts
    save_report_cooldowns()

    await update.message.reply_text("✅ Report sent to admin.\n✅ Report ကို admin ဆီပို့ပြီးပါပြီ။")


async def report_mode_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set automatic report mode: daily, weekly, both, off"""
    if not await can_use_group_admin_feature(update, context):
        await update.message.reply_text("⛔️ ဒီ command ကို group admin တွေသာ သုံးနိုင်ပါတယ်။")
        return

    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    if not context.args:
        await update.message.reply_text("⚠️ Usage: /reportmode daily | weekly | both | off")
        return

    mode = context.args[0].strip().lower()
    if mode not in {'daily', 'weekly', 'both', 'off'}:
        await update.message.reply_text("❌ Mode မှားနေပါတယ်။ daily / weekly / both / off ထဲက တစ်ခုသုံးပါ။")
        return

    settings = ensure_group_report_settings(update.effective_chat.id)
    settings['mode'] = mode
    settings['enabled'] = mode != 'off'
    save_group_report_settings_data()

    await update.message.reply_text(f"✅ Auto report mode ကို {mode} အဖြစ် သတ်မှတ်ပြီးပါပြီ။")


async def report_target_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set report delivery target type"""
    if not await can_use_group_admin_feature(update, context):
        await update.message.reply_text("⛔️ ဒီ command ကို group admin တွေသာ သုံးနိုင်ပါတယ်။")
        return

    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    if not context.args:
        await update.message.reply_text("⚠️ Usage: /reporttarget private | channel")
        return

    target_type = context.args[0].strip().lower()
    if target_type not in {'private', 'channel'}:
        await update.message.reply_text("❌ Target type မှားနေပါတယ်။ private သို့မဟုတ် channel သုံးပါ။")
        return

    settings = ensure_group_report_settings(update.effective_chat.id)
    if target_type == 'channel' and not settings.get('target_chat_id'):
        await update.message.reply_text("⚠️ Channel target သုံးမယ်ဆို `/setreportchannel <channel_chat_id>` ကို အရင်သတ်မှတ်ပါ။")
        return

    settings['target_type'] = target_type
    save_group_report_settings_data()
    await update.message.reply_text(f"✅ Report target ကို {target_type} အဖြစ် ပြောင်းပြီးပါပြီ။")


async def set_report_channel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Save channel chat id for automatic report delivery"""
    if not await can_use_group_admin_feature(update, context):
        await update.message.reply_text("⛔️ ဒီ command ကို group admin တွေသာ သုံးနိုင်ပါတယ်။")
        return

    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    if not context.args:
        await update.message.reply_text("⚠️ Usage: /setreportchannel <channel_chat_id>")
        return

    channel_text = context.args[0].strip()
    try:
        channel_chat_id = int(channel_text)
    except ValueError:
        await update.message.reply_text("❌ Channel chat id က number ဖြစ်ရပါမယ်။ ဥပမာ -1001234567890")
        return

    settings = ensure_group_report_settings(update.effective_chat.id)
    settings['target_chat_id'] = channel_chat_id
    settings['target_type'] = 'channel'

    try:
        target_chat = await context.bot.get_chat(channel_chat_id)
        settings['channel_title'] = getattr(target_chat, 'title', None) or getattr(target_chat, 'full_name', None) or str(channel_chat_id)
    except Exception:
        settings['channel_title'] = str(channel_chat_id)

    save_group_report_settings_data()
    await update.message.reply_text(f"✅ Report channel ကို {settings['channel_title']} ({channel_chat_id}) အဖြစ် သိမ်းပြီးပါပြီ။")


async def report_status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show current automatic report settings"""
    if not await can_use_group_admin_feature(update, context):
        await update.message.reply_text("⛔️ ဒီ command ကို group admin တွေသာ သုံးနိုင်ပါတယ်။")
        return

    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    settings = ensure_group_report_settings(update.effective_chat.id)
    target_text = 'Admin Private Message'
    if settings.get('target_type') == 'channel':
        channel_name = settings.get('channel_title') or settings.get('target_chat_id') or 'Not set'
        target_text = f"Channel ({channel_name})"

    status_text = (
        "📊 Auto Report Status\n\n"
        f"⏰ Schedule: Every day 12:00 AM ({REPORT_TIMEZONE.tzname(None) or 'UTC+06:30'})\n"
        f"📦 Mode: {settings.get('mode', 'both')}\n"
        f"📨 Target: {target_text}\n"
        f"📅 Last Daily Report: {settings.get('last_daily_report_date') or 'Not sent yet'}\n"
        f"🗓 Last Weekly Report: {settings.get('last_weekly_report_end') or 'Not sent yet'}"
    )
    await update.message.reply_text(status_text)


async def daily_report_now(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send daily report immediately for current group"""
    if not await can_use_group_admin_feature(update, context):
        await update.message.reply_text("⛔️ ဒီ command ကို group admin တွေသာ သုံးနိုင်ပါတယ်။")
        return

    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    report_day = now_in_report_timezone() - timedelta(days=1)
    success = await send_group_summary_report(context, update.effective_chat.id, report_type='daily', reference_day=report_day, force=True, update_last_sent=False)
    if success:
        await update.message.reply_text("✅ Daily report ကို ချက်ချင်းပို့ပြီးပါပြီ။")
    else:
        await update.message.reply_text("❌ Daily report ပို့မရပါ။ Bot ကို admin private chat မှာ start လုပ်ထားလား သို့မဟုတ် channel target မှန်လား စစ်ပါ။")


async def weekly_report_now(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send weekly report immediately for current group"""
    if not await can_use_group_admin_feature(update, context):
        await update.message.reply_text("⛔️ ဒီ command ကို group admin တွေသာ သုံးနိုင်ပါတယ်။")
        return

    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    report_day = now_in_report_timezone() - timedelta(days=1)
    success = await send_group_summary_report(context, update.effective_chat.id, report_type='weekly', reference_day=report_day, force=True, update_last_sent=False)
    if success:
        await update.message.reply_text("✅ Weekly report ကို ချက်ချင်းပို့ပြီးပါပြီ။")
    else:
        await update.message.reply_text("❌ Weekly report ပို့မရပါ။ Bot ကို admin private chat မှာ start လုပ်ထားလား သို့မဟုတ် channel target မှန်လား စစ်ပါ။")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command handler"""
    await update.message.reply_text(
        "မင်္ဂလာပါ! 🙏\n\n"
        "Enhanced Auto Reply Bot မှကြိုဆိုပါတယ်။\n"
        "📦 Database Channel: @officalzcko\n"
        "🔄 Auto Backup: Every 6 hours\n\n"
        "/cm - Command များကြည့်ရန်"
    )

async def commands_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show user commands list"""
    commands_text = """
📋 **User Commands:**

👥 **အခြေခံ Commands:**
• `/start` - Bot စတင်ရန်
• `/cm` - User command များကြည့်ရန်
• `/id` - Reply လုပ်ပြီး User ID ကြည့်ရန်
• `/recall` - ကိုယ့် delete လုပ်ပြီးသား နောက်ဆုံးစာကို ပြန်ယူရန်
• `/filters` - Filter များကြည့်ရန်
• `/sudolist` - Admin/Sudo list ကို mention နဲ့ကြည့်ရန်
• `Reply + /report` - Spam/abuse message ကို admin ဆီ report ပို့ရန်
• Auto Report - နေ့စဉ်/အပတ်စဉ် group summary ကို admin PM (သို့) channel ထဲ auto ပို့မယ်
• Assistant ချိတ်ထားပြီး clone mode ဖွင့်ထားလျှင် cloned user style နဲ့ auto reply ပြန်နိုင်မယ်
• Thought Reply Engine က typing signal ကိုမိလျှင် learned reply ကို မြန်မြန်ပြန်ဖို့ကြိုးစားမယ်

🌟 **Welcome/Bye:**
• Group ထဲမှာ welcome/bye message သတ်မှတ်ထားရင် name ကို mention ဖြစ်ပြီး ပြပေးမယ်
• Photo/Video welcome/bye message များလည်း support လုပ်ပါတယ်

ℹ️ **အသုံးပြုနည်း:**
• Filter များက keyword နဲ့ auto reply ပြန်ပေးပါတယ်
• `/id` command က user message ကို reply လုပ်ပြီး user ID ကြည့်နိုင်ပါတယ်
• `/filters` နဲ့ ရရှိနိုင်တဲ့ filter keyword များကို ကြည့်နိုင်ပါတယ်
• `/sudolist` က admin name တွေကို mention ဖြစ်ပြီးပြပေးပါတယ်

👑 **Admin များအတွက်:**
• `/admcm` - Admin command အားလုံးကြည့်ရန်
• `Reply + /info` - User info + Kick/Ban buttons ကြည့်ရန်
"""
    await update.message.reply_text(commands_text, parse_mode='Markdown')

async def admin_commands_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show admin commands list"""
    if not await can_use_group_admin_feature(update, context):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    commands_text = """

📋 **Admin Commands:**

🌟 **Welcome/Bye System:**
• `/setwelcome <text>` - Welcome message သတ်မှတ်ရန် (`name` => mention)
• `/setbye <text>` - Bye message သတ်မှတ်ရန် (`name` => mention)
• `/delwelcome` - Welcome message ဖျက်ရန်
• `/delbye` - Bye message ဖျက်ရန်
• `Photo/Video ကို reply လုပ်ပြီး /setwelcome <text>` - Media welcome သတ်မှတ်ရန်
• `Photo/Video ကို reply လုပ်ပြီး /setbye <text>` - Media bye သတ်မှတ်ရန်
• `/welcome on` - Welcome/Bye system ဖွင့်ရန်
• `/welcome off` - Welcome/Bye system ပိတ်ရန်

🧠 **Digital Clone / Thought Reply:**
• `Reply + /cloneuser` - reply လုပ်ထားတဲ့ user ကို clone target သတ်မှတ်ရန်
• `/cloneuser @username` - username နဲ့ clone target သတ်မှတ်ရန်
• `/clonechat on` - clone mode ဖွင့်ရန်
• `/clonechat off` - clone mode ပိတ်ရန်
• `/ass ...` - assistant shortcut commands (send/react/joinlink/vcjoin/online/typing/clone/roast/protect/watch)
• `/asspanel` - inline assistant control panel
• Clone mode ဖွင့်ထားပြီး Assistant account ချိတ်ထားရင် assistant က cloned user style နဲ့ reply ပြန်နိုင်မယ်
• Thought Reply Engine က typing action ကို detect လုပ်ပြီး learned reply ကို အမြန်ပြန်ဖို့ cache ထားမယ်

🔧 **Filter Management:**
• `/filter <keyword> = <reply>` - Text filter အသစ်ထည့်ရန်
• `Sticker/Photo/Video ကို reply လုပ်ပြီး /filter = <keyword>` - Media filter ထည့်ရန်
• `/delfilter <keyword>` - Filter ဖျက်ရန်
• `/filters` - Filter များကြည့်ရန်
• `/filter_data` - Filter data file ထုတ်ရန်
• `/add_file` - Filter data file ထည့်ရန်

🗑 **Delete Keyword System:**
• `/add_delete_kw <keyword>` - Delete keyword ထည့်ရန်
• `/del_delete_kw <keyword>` - Delete keyword ဖျက်ရန်
• `/delete_kw_list` - Delete keyword များကြည့်ရန်
• `/clear_delete_kw` - Delete keyword အားလုံးဖျက်ရန်

🚨 **Moderation Tools:**
• `Reply + /info` - User info, Premium status, Kick/Ban/Cancel buttons ပြရန်
• `Reply + /report [reason]` - Spam/abuse message ကို admin/dev/owner ဆီချက်ချင်းပို့ရန်
• Report system မှာ reporter တစ်ယောက်ကို 1 minute cooldown သတ်မှတ်ထားပါတယ်
• `/reportmode daily|weekly|both|off` - Auto report mode သတ်မှတ်ရန်
• `/reporttarget private|channel` - Report ပို့မည့်နေရာ သတ်မှတ်ရန်
• `/setreportchannel <channel_id>` - Admin channel id သတ်မှတ်ရန်
• `/reportstatus` - Auto report setting အခြေအနေကြည့်ရန်
• `/dailyreport` - Daily report ကို ချက်ချင်းစမ်းပို့ရန်
• `/weeklyreport` - Weekly report ကို ချက်ချင်းစမ်းပို့ရန်

👤 **Admin Management:**
• `/admin <user_id>` - Admin အသစ်ထည့်ရန် (Dev/Owner ပဲ သုံးနိုင်မယ်)
• `/rmadm <user_id>` - Admin ကိုဖယ်ရှားရန် (Dev/Owner ပဲ သုံးနိုင်မယ်)
• `/admins` - Admin များကြည့်ရန် (name, username, ID ပါဝင်မှုဖြင့်)
• `/sudolist` - Admin များကို mention ဖြစ်ပြီးကြည့်ရန်

👨‍💻 **Dev Management (Owner Only):**
• `/dev <user_id>` - Dev အသစ်ထည့်ရန်
• `/rmdev <user_id>` - Dev ကိုဖယ်ရှားရန်
• `/devs` - Dev များကြည့်ရန်

⚙️ **Bot Control:**
• `/stop_bot` - Bot filter ကို group ထဲမှာ ပိတ်ရန် (hide feature က ဆက်လည်ပတ်မယ်)
• `/start_bot` - Bot ကို group ထဲမှာ ဖွင့်ရန်
• `/update_bot` - Bot file update လုပ်ရန်
• `/file` - Bot နှင့် Filter files zip ထုတ်ရန်

🔄 **Database Channel:**
• `/backup` - Data ကို channel မှာ backup လုပ်ရန် (old backup auto delete)
• `/restore` - Channel ကနေ နောက်ဆုံး backup ပြန်ယူရန်
• `/backup_status` - နောက်ဆုံး backup အခြေအနေကြည့်ရန်

📨 **Message Management (Group Only):**
• `/addmg <message>` - Spam message ထည့်ရန်
• `/mgfile` - Message များကို file ထုတ်ရန်
• `/addmg_file` - Message file ထည့်ရန်
• `/send <user_id> <message>` - User ကို message ပို့ရန်
• `/sendgp <group_id> <message>` - Group ID သုံးပြီး group ကိုစာပို့ရန်
• `/gplist` - Bot ရှိတဲ့ group list (name, ID, link)
• `/broadcast <message>` - Group အားလုံးကိုစာပို့ရန် (sendall alias, ပိုမြန်)
• `Reply + /broadcast` - Message ကို copy broadcast ပို့ရန်
• `Reply + /broadcast forward` - Message ကို forward broadcast ပို့ရန်
• `/gban <user_id/@username>` - User ကို bot ရှိသမျှ group အားလုံးက ban လုပ်ရန်
• `/ungban <user_id/@username>` - Global ban ကို ဖြုတ်ရန်
• `/gmute <user_id/@username>` - User ကို group အားလုံးမှာ auto delete mute လုပ်ရန်
• `/ungmute <user_id/@username>` - Global mute ကို ဖြုတ်ရန်
• `/spm <username/user_id>` - Group ထဲမှာ User ကို spam ပို့ရန်
• `/spm reply` - Message ကို reply လုပ်ပြီး spam ပို့ရန်
• `/stopspm <username/user_id>` - User spam ရပ်ရန်
• `/stopspm reply` - Reply spam ရပ်ရန်

🙈 **Hide User Commands:**
• `/hide` - User message ကို reply လုပ်ပြီး hide လုပ်ရန် (Auto delete)
• `/unhide` - User message ကို reply လုပ်ပြီး unhide လုပ်ရန်
• `/hidelist` - Hidden user များကြည့်ရန်

🤖 **Assistant Commands:**
• `/add_ast` - Telegram Assistant account ချိတ်ရန်
• `/ast_status` - Assistant status ကြည့်ရန်
• `/disconnect_ast` - Assistant ချိတ်ဆက်မှု ဖြုတ်ရန်
• `/join <group_link>` - Assistant ကို group ကို join လုပ်ရန်
• `/join_bot` - Assistant ရှိတဲ့ group မှာ main bot ကို add & admin ပေးမယ်
• `/join_ast` - Bot ရှိတဲ့ group မှာ assistant ကို ခေါ်ပြီး admin ပေးမယ်
• `/recall` - User တစ်ယောက်ရဲ့ delete လုပ်ပြီးသား နောက်ဆုံးစာကို ပြန်ခေါ်ရန် (admin က reply + /recall နဲ့ target user ကိုကြည့်နိုင်)

ℹ️ **အသုံးပြုနည်း:**
Filter ထည့်ရန်: `/filter Hello Baby = Hi baby`
Media Filter: Sticker/Photo/Video ကို reply လုပ်ပြီး `/filter = hi`
Delete Keyword: `/add_delete_kw spam_word`
Message ထည့်ရန်: `/addmg Hello World!`
Group ကိုစာပို့: `/sendgp -1001234567890 Hello!`
Group List: `/gplist`
Group အားလုံးကိုစာပို့: `/broadcast Hello everyone!`
Reply Copy Broadcast: Message ကို reply လုပ်ပြီး `/broadcast`
Reply Forward Broadcast: Message ကို reply လုပ်ပြီး `/broadcast forward`
Global Ban: `/gban 123456789`, `/gban @username`, or reply + `/gban`
Global Mute: `/gmute 123456789`, `/gmute @username`, or reply + `/gmute`
User Spam: `/spm @username` သို့မဟုတ် `/spm 123456789`
Reply Spam: Message ကို reply လုပ်ပြီး `/spm reply`
Hide User: User message ကို reply လုပ်ပြီး `/hide`
Welcome Message: `/setwelcome Welcome name`
Bye Message: `/setbye Bye name`
Media Welcome: Photo/Video ကို reply လုပ်ပြီး `/setwelcome Welcome name`
Welcome Toggle: `/welcome on` or `/welcome off`
Assistant Join: `/join https://t.me/grouplink`

⚠️ **အရေးကြီး:** 
• `/stop_bot` သည် filter ကိုဘဲ ရပ်ပါတယ်။ Hide feature က ဆက်လည်ပတ်နေပါမယ်။
• Delete keyword တွေပါတဲ့ message တွေကို auto delete လုပ်ပါတယ်။
• Backup အသစ်လုပ်တိုင်း old backup file ကို auto delete လုပ်ပါတယ်။

"""
    await update.message.reply_text(commands_text, parse_mode='Markdown')

async def backup_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manual backup command"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    await update.message.reply_text("🔄 Backup လုပ်နေပါသည်...")
    
    success = await backup_to_channel(context)
    
    if success:
        await update.message.reply_text(
            f"✅ **Backup အောင်မြင်ပါသည်!**\n\n"
            f"📦 Channel: {DATABASE_CHANNEL}\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text("❌ Backup မအောင်မြင်ပါ။ Log ကိုစစ်ကြည့်ပါ။")

async def restore_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manual restore command"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    await update.message.reply_text("🔄 Data ပြန်ယူနေပါသည်...")
    
    success = await restore_from_channel(context)
    
    if success:
        await update.message.reply_text(
            f"✅ **Data ပြန်ယူမှု အောင်မြင်ပါသည်!**\n\n"
            f"📦 Channel: {DATABASE_CHANNEL}\n"
            f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"🔄 Data အားလုံး ပြန်ယူပြီးပါပြီ။",
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text("❌ Data ပြန်ယူမှု မအောင်မြင်ပါ။")

async def backup_status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Check backup status"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    if 'latest_backup' in bot_instance.backup_message_ids:
        backup_info = bot_instance.backup_message_ids['latest_backup']
        status_text = f"""
📊 **Backup Status**

✅ နောက်ဆုံး Backup ရှိပါသည်

📦 **Backup Information:**
• File: `{backup_info['filename']}`
• Time: `{backup_info['timestamp']}`
• Message ID: `{backup_info['message_id']}`
• Channel: {DATABASE_CHANNEL}

🔄 **Auto Backup:** Every 6 hours
"""
    else:
        status_text = f"""
📊 **Backup Status**

⚠️ Backup မရှိသေးပါ

📦 Channel: {DATABASE_CHANNEL}
💡 `/backup` command နဲ့ backup လုပ်နိုင်ပါတယ်
"""
    
    await update.message.reply_text(status_text, parse_mode='Markdown')

async def get_user_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Get user ID from replied message or show own ID"""
    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        user_id = update.message.reply_to_message.from_user.id
        username = update.message.reply_to_message.from_user.username
        first_name = update.message.reply_to_message.from_user.first_name or "Unknown"

        response = f"👤 **User Information:**\n\n"
        response += f"🆔 User ID: `{user_id}`\n"
        response += f"👤 Name: {first_name}\n"
        if username:
            response += f"📝 Username: @{username}\n"
    else:
        user_id = update.effective_user.id
        username = update.effective_user.username
        first_name = update.effective_user.first_name or "Unknown"

        response = f"👤 **Your Information:**\n\n"
        response += f"🆔 User ID: `{user_id}`\n"
        response += f"👤 Name: {first_name}\n"
        if username:
            response += f"📝 Username: @{username}\n"

    await update.message.reply_text(response, parse_mode='Markdown')

# ============= DELETE KEYWORD SYSTEM =============

async def add_delete_keyword(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Add keyword for auto delete"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    try:
        keyword = update.message.text[16:].strip()  # /add_delete_kw
        
        if not keyword:
            await update.message.reply_text(
                "❌ Keyword ထည့်ပါ။\n"
                "✅ Example: `/add_delete_kw spam_word`"
            )
            return
        
        if keyword not in bot_instance.delete_keywords:
            bot_instance.delete_keywords.append(keyword)
            bot_instance.save_delete_keywords()
            
            await backup_to_channel(context)
            
            await update.message.reply_text(
                f"✅ Delete keyword ထည့်ပြီးပါပြီ!\n\n"
                f"🔑 Keyword: `{keyword}`\n"
                f"📊 Total: {len(bot_instance.delete_keywords)} keywords\n\n"
                f"🗑 `{keyword}` ပါတဲ့ message တွေကို auto delete လုပ်ပါမယ်။",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                f"⚠️ `{keyword}` ရှိပြီးသားပါ။",
                parse_mode='Markdown'
            )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def delete_delete_keyword(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete keyword from auto delete list"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    try:
        keyword = update.message.text[16:].strip()  # /del_delete_kw
        
        if keyword in bot_instance.delete_keywords:
            bot_instance.delete_keywords.remove(keyword)
            bot_instance.save_delete_keywords()
            
            await backup_to_channel(context)
            
            await update.message.reply_text(
                f"✅ Delete keyword ဖျက်ပြီးပါပြီ!\n\n"
                f"🔑 Keyword: `{keyword}`\n"
                f"📊 Remaining: {len(bot_instance.delete_keywords)} keywords",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                f"❌ `{keyword}` မတွေ့ပါ။",
                parse_mode='Markdown'
            )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def list_delete_keywords(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all delete keywords"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    if not bot_instance.delete_keywords:
        await update.message.reply_text("⚠️ Delete keyword များမရှိသေးပါ။")
        return
    
    keywords_list = "🗑 **Delete Keywords:**\n\n"
    for i, keyword in enumerate(bot_instance.delete_keywords, 1):
        keywords_list += f"{i}. `{keyword}`\n"
    
    keywords_list += f"\n📊 Total: {len(bot_instance.delete_keywords)} keywords"
    
    await update.message.reply_text(keywords_list, parse_mode='Markdown')

async def clear_delete_keywords(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clear all delete keywords"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    bot_instance.delete_keywords = []
    bot_instance.save_delete_keywords()
    
    await backup_to_channel(context)
    
    await update.message.reply_text(
        "✅ Delete keyword များအားလုံး ဖျက်ပြီးပါပြီ!\n\n"
        "📦 Auto backup လုပ်ပြီးပါပြီ။"
    )

# ============= WELCOME / BYE MANAGEMENT =============

async def set_welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set welcome message with optional replied photo/video"""
    if not await can_manage_group_welcome(update, context):
        await update.message.reply_text("⛔️ ဒီ command ကို bot owner / dev / bot admin / group admin တွေသာ သုံးနိုင်ပါတယ်။")
        return

    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    try:
        text = " ".join(context.args).strip()
        replied_message = update.message.reply_to_message
        media_data = extract_welcome_media_data(replied_message, text)

        if not text and not media_data:
            await update.message.reply_text(
                "❌ Welcome message မတွေ့ပါ။\n"
                "✅ Example: `/setwelcome Welcome name`\n"
                "✅ Media အတွက် Photo/Video ကို reply လုပ်ပြီး `/setwelcome Welcome name`",
                parse_mode='Markdown'
            )
            return

        group_settings = get_group_welcome_settings(update.effective_chat.id)
        group_settings["enabled"] = True

        if media_data:
            group_settings["welcome"] = {
                "type": media_data["type"],
                "file_id": media_data["file_id"],
                "template": WELCOME_VIP_TEMPLATE,
                "text": text
            }
            media_label = media_data["type"].capitalize()
        else:
            group_settings["welcome"] = {
                "type": "text",
                "template": WELCOME_VIP_TEMPLATE,
                "text": text
            }
            media_label = "Text"

        bot_instance.save_welcome_settings()
        await backup_to_channel(context)

        await update.message.reply_text(
            "✅ Welcome message သိမ်းပြီးပါပြီ!\n\n"
            f"🎯 Type: <b>{html.escape(media_label)}</b>\n"
            "👤 <code>{mention}</code> ကို member mention အဖြစ်ပြပါမယ်။\n"
            "🌐 ဒီ group မှာ filter ပိတ်ထားလည်း welcome/bye ဆက်အလုပ်လုပ်ပါမယ်။\n\n"
            "📦 Auto backup လုပ်ပြီးပါပြီ။",
            parse_mode='HTML'
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def set_bye(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set bye message with optional replied photo/video"""
    if not await can_manage_group_welcome(update, context):
        await update.message.reply_text("⛔️ ဒီ command ကို bot owner / dev / bot admin / group admin တွေသာ သုံးနိုင်ပါတယ်။")
        return

    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    try:
        text = " ".join(context.args).strip()
        replied_message = update.message.reply_to_message
        media_data = extract_welcome_media_data(replied_message, text)

        if not text and not media_data:
            await update.message.reply_text(
                "❌ Bye message မတွေ့ပါ။\n"
                "✅ Example: `/setbye Bye name`\n"
                "✅ Media အတွက် Photo/Video ကို reply လုပ်ပြီး `/setbye Bye name`",
                parse_mode='Markdown'
            )
            return

        group_settings = get_group_welcome_settings(update.effective_chat.id)
        group_settings["enabled"] = True

        if media_data:
            group_settings["bye"] = {
                "type": media_data["type"],
                "file_id": media_data["file_id"],
                "template": GOODBYE_VIP_TEMPLATE,
                "text": text
            }
            media_label = media_data["type"].capitalize()
        else:
            group_settings["bye"] = {
                "type": "text",
                "template": GOODBYE_VIP_TEMPLATE,
                "text": text
            }
            media_label = "Text"

        bot_instance.save_welcome_settings()
        await backup_to_channel(context)

        await update.message.reply_text(
            "✅ Bye message သိမ်းပြီးပါပြီ!\n\n"
            f"🎯 Type: <b>{html.escape(media_label)}</b>\n"
            "👤 <code>{mention}</code> ကို member mention အဖြစ်ပြပါမယ်။\n"
            "🌐 ဒီ group မှာ filter ပိတ်ထားလည်း welcome/bye ဆက်အလုပ်လုပ်ပါမယ်။\n\n"
            "📦 Auto backup လုပ်ပြီးပါပြီ။",
            parse_mode='HTML'
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def del_welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete welcome message for current group"""
    if not await can_manage_group_welcome(update, context):
        await update.message.reply_text("⛔️ ဒီ command ကို bot owner / dev / bot admin / group admin တွေသာ သုံးနိုင်ပါတယ်။")
        return

    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    try:
        group_settings = get_group_welcome_settings(update.effective_chat.id)
        if not group_settings.get("welcome"):
            await update.message.reply_text("ℹ️ ဒီ group မှာ Welcome message မသတ်မှတ်ထားသေးပါ။")
            return

        group_settings["welcome"] = None
        bot_instance.save_welcome_settings()
        await backup_to_channel(context)

        await update.message.reply_text(
            "✅ Welcome message ဖျက်ပြီးပါပြီ။\n\n"
            "📦 Auto backup လုပ်ပြီးပါပြီ။"
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def del_bye(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete bye message for current group"""
    if not await can_manage_group_welcome(update, context):
        await update.message.reply_text("⛔️ ဒီ command ကို bot owner / dev / bot admin / group admin တွေသာ သုံးနိုင်ပါတယ်။")
        return

    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    try:
        group_settings = get_group_welcome_settings(update.effective_chat.id)
        if not group_settings.get("bye"):
            await update.message.reply_text("ℹ️ ဒီ group မှာ Bye message မသတ်မှတ်ထားသေးပါ။")
            return

        group_settings["bye"] = None
        bot_instance.save_welcome_settings()
        await backup_to_channel(context)

        await update.message.reply_text(
            "✅ Bye message ဖျက်ပြီးပါပြီ။\n\n"
            "📦 Auto backup လုပ်ပြီးပါပြီ။"
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def toggle_welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Enable or disable welcome/bye system in current group"""
    if not await can_manage_group_welcome(update, context):
        await update.message.reply_text("⛔️ ဒီ command ကို bot owner / dev / bot admin / group admin တွေသာ သုံးနိုင်ပါတယ်။")
        return

    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return

    if not context.args or context.args[0].lower() not in ['on', 'off']:
        await update.message.reply_text(
            "❌ Format မှားနေပါသည်။\n"
            "✅ `/welcome on`\n"
            "✅ `/welcome off`",
            parse_mode='Markdown'
        )
        return

    try:
        state = context.args[0].lower()
        group_settings = get_group_welcome_settings(update.effective_chat.id)
        group_settings["enabled"] = state == 'on'
        bot_instance.save_welcome_settings()
        await backup_to_channel(context)

        await update.message.reply_text(
            f"✅ Welcome/Bye system ကို ဒီ group မှာ <b>{'ဖွင့်' if state == 'on' else 'ပိတ်'}</b> လိုက်ပါပြီ။\n\n"
            "📦 Auto backup လုပ်ပြီးပါပြီ။",
            parse_mode='HTML'
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def handle_new_chat_members(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send welcome message for newly joined members"""
    if not update.message or not update.message.new_chat_members:
        return

    for member in update.message.new_chat_members:
        bot_instance.remember_group_member(update.effective_chat.id, member)
        record_group_join(update.effective_chat.id, member, getattr(update.effective_chat, 'title', None) or getattr(update.effective_chat, 'full_name', None) or '')
        ensure_group_report_settings(update.effective_chat.id)

    group_settings = bot_instance.welcome_settings.get(str(update.effective_chat.id), {})
    if not group_settings.get("enabled", True):
        return

    welcome_data = group_settings.get("welcome")
    if not welcome_data:
        return

    for member in update.message.new_chat_members:
        if member.id == context.bot.id:
            continue
        try:
            await send_group_welcome_message(update.message, member, welcome_data)
        except Exception as e:
            logger.error(f"Welcome message error: {e}")


async def handle_left_chat_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send bye message when a member leaves"""
    if not update.message or not update.message.left_chat_member:
        return

    member = update.message.left_chat_member
    if member.id == context.bot.id:
        return

    bot_instance.forget_group_member(update.effective_chat.id, member.id)
    record_group_leave(update.effective_chat.id, member, getattr(update.effective_chat, 'title', None) or getattr(update.effective_chat, 'full_name', None) or '')
    ensure_group_report_settings(update.effective_chat.id)

    group_settings = bot_instance.welcome_settings.get(str(update.effective_chat.id), {})
    if not group_settings.get("enabled", True):
        return

    bye_data = group_settings.get("bye")
    if not bye_data:
        return

    try:
        await send_group_welcome_message(update.message, member, bye_data)
    except Exception as e:
        logger.error(f"Bye message error: {e}")


# ============= FILTER MANAGEMENT =============

async def add_filter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Add new text or media filter"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return

    try:
        command_text = update.message.text or ""
        text = command_text[len('/filter'):].strip()
        replied_message = update.message.reply_to_message
        media_data = extract_media_filter_data(replied_message)

        if media_data:
            if '=' not in text:
                await update.message.reply_text(
                    "❌ Media filter format မှားနေပါသည်။\n"
                    "✅ Sticker/Photo/Video ကို reply လုပ်ပြီး `/filter = keyword` လို့သုံးပါ။",
                    parse_mode='Markdown'
                )
                return

            left_side, right_side = text.split('=', 1)
            keyword = right_side.strip() or left_side.strip()

            if not keyword:
                await update.message.reply_text(
                    "❌ Keyword မတွေ့ပါ။\n"
                    "✅ Example: reply media + `/filter = hi`",
                    parse_mode='Markdown'
                )
                return

            bot_instance.filters[keyword] = media_data
            bot_instance.save_filters()
            bot_instance.clear_auto_learn_phrase(keyword)
            await backup_to_channel(context)

            media_label = media_data['type'].capitalize()
            await update.message.reply_text(
                f"✅ {media_label} filter ထည့်ပြီးပါပြီ!\n\n"
                f"🔑 Keyword: <code>{html.escape(keyword)}</code>\n"
                f"🎯 Type: <b>{html.escape(media_data['type'])}</b>\n\n"
                f"📦 Auto backup လုပ်ပြီးပါပြီ။",
                parse_mode='HTML'
            )
            return

        if '=' not in text:
            await update.message.reply_text(
                "❌ Format မှားနေပါသည်။\n"
                "✅ Text filter: `/filter keyword = reply`\n"
                "✅ Media filter: media ကို reply လုပ်ပြီး `/filter = keyword`",
                parse_mode='Markdown'
            )
            return

        keyword, reply = text.split('=', 1)
        keyword = keyword.strip()
        reply = reply.strip()

        if not keyword or not reply:
            await update.message.reply_text(
                "❌ Keyword သို့မဟုတ် reply မပြည့်စုံပါ။\n"
                "✅ Example: `/filter hello = hi`",
                parse_mode='Markdown'
            )
            return

        bot_instance.filters[keyword] = reply
        bot_instance.save_filters()
        bot_instance.clear_auto_learn_phrase(keyword)
        await backup_to_channel(context)

        await update.message.reply_text(
            f"✅ Text filter ထည့်ပြီးပါပြီ!\n\n"
            f"🔑 Keyword: <code>{html.escape(keyword)}</code>\n"
            f"💬 Reply: <code>{html.escape(reply)}</code>\n\n"
            f"📦 Auto backup လုပ်ပြီးပါပြီ။",
            parse_mode='HTML'
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def delete_filter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete filter"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    try:
        keyword = update.message.text[11:].strip()
        
        if keyword in bot_instance.filters:
            del bot_instance.filters[keyword]
            bot_instance.save_filters()
            
            await backup_to_channel(context)
            
            await update.message.reply_text(
                f"✅ Filter ဖျက်ပြီးပါပြီ!\n\n"
                f"🔑 Keyword: `{keyword}`\n\n"
                f"📦 Auto backup လုပ်ပြီးပါပြီ။",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(f"❌ `{keyword}` filter မတွေ့ပါ။", parse_mode='Markdown')
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def list_filters(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all filters including media filters"""
    if not bot_instance.filters:
        await update.message.reply_text("⚠️ Filter များမရှိသေးပါ။")
        return

    filters_list = "📋 <b>Filter များ:</b>\n\n"
    for i, (keyword, reply) in enumerate(bot_instance.filters.items(), 1):
        filter_type = get_filter_type(reply)
        preview = get_filter_preview(reply)
        preview = preview if len(preview) <= 50 else preview[:47] + "..."
        filters_list += (
            f"{i}. <code>{html.escape(keyword)}</code> ➜ "
            f"{html.escape(preview)} <b>({html.escape(filter_type)})</b>\n"
        )

    filters_list += f"\n📊 Total: {len(bot_instance.filters)} filters"

    await update.message.reply_text(filters_list, parse_mode='HTML')

async def add_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Add new admin"""
    if not bot_instance.is_dev(update.effective_user.id):
        await update.message.reply_text("⛔️ Owner/Dev ပဲ admin ထည့်နိုင်ပါတယ်။")
        return
    
    try:
        user_id = int(context.args[0])
        bot_instance.admins.add(user_id)
        bot_instance.save_admins()
        
        await backup_to_channel(context)
        
        await update.message.reply_text(
            f"✅ Admin အသစ်ထည့်ပြီးပါပြီ!\n\n"
            f"👤 User ID: `{user_id}`\n\n"
            f"📦 Auto backup လုပ်ပြီးပါပြီ။",
            parse_mode='Markdown'
        )
    except (IndexError, ValueError):
        await update.message.reply_text("❌ User ID မှားနေပါသည်။\n✅ Example: `/admin 123456789`")

async def remove_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Remove admin"""
    if not bot_instance.is_dev(update.effective_user.id):
        await update.message.reply_text("⛔️ Owner/Dev ပဲ admin ဖျက်နိုင်ပါတယ်။")
        return
    
    try:
        user_id = int(context.args[0])
        if user_id == OWNER_ID:
            await update.message.reply_text("❌ Owner ကို ဖျက်လို့မရပါ။")
            return
        
        if user_id in bot_instance.admins:
            bot_instance.admins.remove(user_id)
            bot_instance.save_admins()
            
            await backup_to_channel(context)
            
            await update.message.reply_text(
                f"✅ Admin ဖျက်ပြီးပါပြီ!\n\n"
                f"👤 User ID: `{user_id}`\n\n"
                f"📦 Auto backup လုပ်ပြီးပါပြီ။",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(f"❌ `{user_id}` သည် admin မဟုတ်ပါ။", parse_mode='Markdown')
    except (IndexError, ValueError):
        await update.message.reply_text("❌ User ID မှားနေပါသည်။\n✅ Example: `/rmadm 123456789`")

async def list_admins(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all admins with name and username"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    admins_list = "👥 **Admin များ:**\n\n"
    
    # Get owner info
    try:
        owner_chat = await context.bot.get_chat(OWNER_ID)
        owner_name = owner_chat.first_name or "Unknown"
        owner_username = f"@{owner_chat.username}" if owner_chat.username else "No username"
        admins_list += f"👑 Owner:\n"
        admins_list += f"   Name: {owner_name}\n"
        admins_list += f"   Username: {owner_username}\n"
        admins_list += f"   ID: `{OWNER_ID}`\n\n"
    except:
        admins_list += f"👑 Owner: `{OWNER_ID}`\n\n"
    
    if len(bot_instance.admins) > 1:
        admins_list += "👤 **Other Admins:**\n\n"
        admin_count = 0
        for admin_id in bot_instance.admins:
            if admin_id != OWNER_ID:
                admin_count += 1
                try:
                    admin_chat = await context.bot.get_chat(admin_id)
                    admin_name = admin_chat.first_name or "Unknown"
                    admin_username = f"@{admin_chat.username}" if admin_chat.username else "No username"
                    admins_list += f"{admin_count}. **{admin_name}**\n"
                    admins_list += f"   Username: {admin_username}\n"
                    admins_list += f"   ID: `{admin_id}`\n\n"
                except:
                    admins_list += f"{admin_count}. ID: `{admin_id}`\n\n"
        admins_list += f"📊 Total Admins: {len(bot_instance.admins)}"
    else:
        admins_list += "⚠️ Admin အခြားမရှိသေးပါ။"
    
    await update.message.reply_text(admins_list, parse_mode='Markdown')

async def sudo_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show sudo/admin list with mentions"""
    ordered_ids = []
    for user_id in [OWNER_ID] + sorted(bot_instance.admins) + sorted(bot_instance.devs):
        if user_id not in ordered_ids:
            ordered_ids.append(user_id)

    if not ordered_ids:
        await update.message.reply_text("⚠️ Sudo list မရှိသေးပါ။")
        return

    lines = ["👑 <b>Sudo List</b>", ""]

    for index, user_id in enumerate(ordered_ids, 1):
        roles = []
        if user_id == OWNER_ID:
            roles.append("Owner")
        if user_id in bot_instance.devs and user_id != OWNER_ID:
            roles.append("Dev")
        if user_id in bot_instance.admins and user_id != OWNER_ID:
            roles.append("Admin")

        role_text = " / ".join(roles) if roles else "Admin"

        try:
            user_chat = await context.bot.get_chat(user_id)
            display_name = getattr(user_chat, 'full_name', None) or user_chat.first_name or f"User {user_id}"
            mention = f'<a href="tg://user?id={user_id}">{html.escape(display_name)}</a>'
            lines.append(f"{index}. {mention} - <b>{html.escape(role_text)}</b>")
        except Exception:
            lines.append(f"{index}. <code>{user_id}</code> - <b>{html.escape(role_text)}</b>")

    lines.append("")
    lines.append(f"📊 Total: {len(ordered_ids)}")
    await update.message.reply_text("\n".join(lines), parse_mode='HTML', disable_web_page_preview=True)

async def add_dev(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Add new dev"""
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("⛔️ Owner ပဲ dev ထည့်နိုင်ပါတယ်။")
        return
    
    try:
        user_id = int(context.args[0])
        bot_instance.devs.add(user_id)
        bot_instance.save_devs()
        
        await backup_to_channel(context)
        
        await update.message.reply_text(
            f"✅ Dev အသစ်ထည့်ပြီးပါပြီ!\n\n"
            f"👤 User ID: `{user_id}`\n"
            f"👨‍💻 Dev များသည် admin များကို add/remove လုပ်နိုင်ပါတယ်။\n\n"
            f"📦 Auto backup လုပ်ပြီးပါပြီ။",
            parse_mode='Markdown'
        )
    except (IndexError, ValueError):
        await update.message.reply_text("❌ User ID မှားနေပါသည်။\n✅ Example: `/dev 123456789`")

async def remove_dev(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Remove dev"""
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("⛔️ Owner ပဲ dev ဖျက်နိုင်ပါတယ်။")
        return
    
    try:
        user_id = int(context.args[0])
        
        if user_id in bot_instance.devs:
            bot_instance.devs.remove(user_id)
            bot_instance.save_devs()
            
            await backup_to_channel(context)
            
            await update.message.reply_text(
                f"✅ Dev ဖျက်ပြီးပါပြီ!\n\n"
                f"👤 User ID: `{user_id}`\n\n"
                f"📦 Auto backup လုပ်ပြီးပါပြီ။",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(f"❌ `{user_id}` သည် dev မဟုတ်ပါ။", parse_mode='Markdown')
    except (IndexError, ValueError):
        await update.message.reply_text("❌ User ID မှားနေပါသည်။\n✅ Example: `/rmdev 123456789`")

async def list_devs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all devs with name and username"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    devs_list = "👨‍💻 **Dev များ:**\n\n"
    
    if bot_instance.devs:
        dev_count = 0
        for dev_id in bot_instance.devs:
            dev_count += 1
            try:
                dev_chat = await context.bot.get_chat(dev_id)
                dev_name = dev_chat.first_name or "Unknown"
                dev_username = f"@{dev_chat.username}" if dev_chat.username else "No username"
                devs_list += f"{dev_count}. **{dev_name}**\n"
                devs_list += f"   Username: {dev_username}\n"
                devs_list += f"   ID: `{dev_id}`\n\n"
            except:
                devs_list += f"{dev_count}. ID: `{dev_id}`\n\n"
        devs_list += f"\n📊 Total Devs: {len(bot_instance.devs)}"
        devs_list += f"\n\nℹ️ Dev များသည် admin များကို add/remove လုပ်နိုင်ပါတယ်။"
    else:
        devs_list += "⚠️ Dev များမရှိသေးပါ။"
    
    await update.message.reply_text(devs_list, parse_mode='Markdown')

async def stop_bot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Stop bot filter in specific group only (hide feature continues to work)"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    # Check if in group
    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return
    
    group_id = str(update.effective_chat.id)
    bot_instance.bot_active_groups[group_id] = False
    bot_instance.save_bot_active_groups()
    
    await backup_to_channel(context)
    
    await update.message.reply_text(
        "🛑 Bot filter ကို ဒီ group မှာ ပိတ်လိုက်ပါပြီ။\n\n"
        "📦 Data backup လုပ်ပြီးပါပြီ။\n"
        "🔄 `/start_bot` နဲ့ ပြန်ဖွင့်နိုင်ပါတယ်။\n\n"
        "ℹ️ **အရေးကြီး:**\n"
        "• Filter ဘဲ ရပ်ပါတယ်\n"
        "• `/hide` command နဲ့ စာဖျက်တဲ့လုပ်ငန်းစဥ်တွေ ဆက်လည်ပတ်နေပါမယ်\n"
        "• Delete keyword system လည်း ဆက်လည်ပတ်နေပါမယ်\n"
        "• တခြား group များမှာ filter ဆက်လည်ပတ်နေပါလိမ့်မယ်"
    )

async def start_bot_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start bot in specific group only"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    # Check if in group
    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return
    
    group_id = str(update.effective_chat.id)
    bot_instance.bot_active_groups[group_id] = True
    bot_instance.save_bot_active_groups()
    
    await update.message.reply_text(
        "✅ Bot filter ကို ဒီ group မှာ ဖွင့်လိုက်ပါပြီ။\n\n"
        "🤖 Filter တွေက အခုကစပြီး active ဖြစ်ပါပြီ။"
    )

async def export_filter_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Export filter data as JSON file"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    try:
        json_data = json.dumps(bot_instance.filters, ensure_ascii=False, indent=2)
        file_bytes = io.BytesIO(json_data.encode('utf-8'))
        file_bytes.name = 'filters.json'
        
        await update.message.reply_document(
            document=file_bytes,
            filename='filters.json',
            caption=f"📊 **Filter Data**\n\nTotal Filters: {len(bot_instance.filters)}"
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def import_filter_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Import filter data from JSON file"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    bot_instance.waiting_for_filter_file[update.effective_user.id] = True
    await update.message.reply_text(
        "📤 Filter JSON file ကို ပို့ပါ။\n"
        "⚠️ File format: JSON"
    )

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle document uploads"""
    user_id = update.effective_user.id
    
    if user_id in bot_instance.waiting_for_filter_file:
        try:
            file = await update.message.document.get_file()
            file_bytes = await file.download_as_bytearray()
            
            filters_data = json.loads(file_bytes.decode('utf-8'))
            
            bot_instance.filters.update(filters_data)
            bot_instance.save_filters()
            
            await backup_to_channel(context)
            
            del bot_instance.waiting_for_filter_file[user_id]
            
            await update.message.reply_text(
                f"✅ Filter များ import လုပ်ပြီးပါပြီ!\n\n"
                f"📊 Total Filters: {len(bot_instance.filters)}\n\n"
                f"📦 Auto backup လုပ်ပြီးပါပြီ။"
            )
        except Exception as e:
            await update.message.reply_text(f"❌ Error: {str(e)}")
            del bot_instance.waiting_for_filter_file[user_id]
    
    elif user_id in bot_instance.waiting_for_message_file:
        try:
            file = await update.message.document.get_file()
            file_bytes = await file.download_as_bytearray()
            
            messages_data = json.loads(file_bytes.decode('utf-8'))
            
            if not isinstance(messages_data, list):
                await update.message.reply_text("❌ File format မှားနေပါသည်။")
                del bot_instance.waiting_for_message_file[user_id]
                return
            
            bot_instance.messages.extend(messages_data)
            bot_instance.save_messages()
            
            await backup_to_channel(context)
            
            del bot_instance.waiting_for_message_file[user_id]
            
            await update.message.reply_text(
                f"✅ Message များ import လုပ်ပြီးပါပြီ!\n\n"
                f"📊 Total Messages: {len(bot_instance.messages)}\n\n"
                f"📦 Auto backup လုပ်ပြီးပါပြီ။"
            )
        except Exception as e:
            await update.message.reply_text(f"❌ Error: {str(e)}")
            del bot_instance.waiting_for_message_file[user_id]
    
    elif user_id in bot_instance.waiting_for_bot_file:
        try:
            file = await update.message.document.get_file()
            file_bytes = await file.download_as_bytearray()
            
            with open(__file__, 'wb') as f:
                f.write(file_bytes)
            
            del bot_instance.waiting_for_bot_file[user_id]
            
            await update.message.reply_text(
                "✅ Bot file update လုပ်ပြီးပါပြီ!\n\n"
                "🔄 Bot ကို restart လုပ်ပါ။"
            )
        except Exception as e:
            await update.message.reply_text(f"❌ Error: {str(e)}")
            del bot_instance.waiting_for_bot_file[user_id]

async def add_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Add spam message"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return
    
    try:
        message = update.message.text[7:].strip()
        
        if not message:
            await update.message.reply_text(
                "❌ Message ထည့်ပါ။\n"
                "✅ Example: `/addmg Hello World!`"
            )
            return
        
        bot_instance.messages.append(message)
        bot_instance.save_messages()
        
        await backup_to_channel(context)
        
        await update.message.reply_text(
            f"✅ Message ထည့်ပြီးပါပြီ!\n\n"
            f"💬 Message: `{message}`\n"
            f"📊 Total Messages: {len(bot_instance.messages)}\n\n"
            f"📦 Auto backup လုပ်ပြီးပါပြီ။",
            parse_mode='Markdown'
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def export_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Export messages as JSON file"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return
    
    try:
        if not bot_instance.messages:
            await update.message.reply_text("⚠️ Message များမရှိသေးပါ။")
            return
        
        json_data = json.dumps(bot_instance.messages, ensure_ascii=False, indent=2)
        file_bytes = io.BytesIO(json_data.encode('utf-8'))
        file_bytes.name = 'messages.json'
        
        await update.message.reply_document(
            document=file_bytes,
            filename='messages.json',
            caption=f"📊 **Message Data**\n\nTotal Messages: {len(bot_instance.messages)}",
            parse_mode='Markdown'
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def import_message_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Import messages from JSON file"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return
    
    bot_instance.waiting_for_message_file[update.effective_user.id] = True
    await update.message.reply_text(
        "📤 Message JSON file ကို ပို့ပါ။\n"
        "⚠️ File format: JSON"
    )

async def send_message_to_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send message to specific user"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    try:
        if len(context.args) < 2:
            await update.message.reply_text(
                "❌ Format မှားနေပါသည်။\n"
                "✅ Example: `/send 123456789 Hello!`"
            )
            return
        
        user_id = int(context.args[0])
        message = ' '.join(context.args[1:])
        
        await context.bot.send_message(chat_id=user_id, text=message)
        await update.message.reply_text(
            f"✅ Message ပို့ပြီးပါပြီ!\n\n"
            f"👤 User ID: `{user_id}`\n"
            f"💬 Message: `{message}`",
            parse_mode='Markdown'
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def send_to_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send message to specific group by ID"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    try:
        if len(context.args) < 2:
            await update.message.reply_text(
                "❌ Format မှားနေပါသည်။\n"
                "✅ Example: `/sendgp -1001234567890 Hello Group!`\n"
                "💡 Group ID ကို `/gplist` နဲ့ ကြည့်နိုင်ပါတယ်။"
            )
            return
        
        group_id = int(context.args[0])
        message = ' '.join(context.args[1:])
        
        # Try to send message
        sent_message = await context.bot.send_message(chat_id=group_id, text=message)
        
        # Get group info
        try:
            chat = await context.bot.get_chat(group_id)
            group_name = chat.title or "Unknown Group"
        except:
            group_name = "Unknown Group"
        
        await update.message.reply_text(
            f"✅ Message ပို့ပြီးပါပြီ!\n\n"
            f"👥 Group: {group_name}\n"
            f"🆔 Group ID: `{group_id}`\n"
            f"💬 Message: `{message}`",
            parse_mode='Markdown'
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}\n\n💡 Group ID မှန်ကန်မှု၊ Bot က group member ဖြစ်မှုကို စစ်ကြည့်ပါ။")

async def list_groups(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all groups where bot is member with name, ID and invite link"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    try:
        await update.message.reply_text("🔄 Group list ထုတ်နေပါသည်... ခဏစောင့်ပါ...")
        
        groups_info = []
        
        # Get all updates to find groups
        # We'll use the bot_active_groups data as a starting point
        checked_groups = set()
        
        # Check groups from bot_active_groups
        for group_id_str in bot_instance.bot_active_groups.keys():
            try:
                group_id = int(group_id_str)
                if group_id in checked_groups:
                    continue
                checked_groups.add(group_id)
                
                chat = await context.bot.get_chat(group_id)
                
                # Check if bot is still a member
                try:
                    bot_member = await context.bot.get_chat_member(group_id, context.bot.id)
                    if bot_member.status in ['left', 'kicked']:
                        continue
                except:
                    continue
                
                group_name = chat.title or "Unknown Group"
                
                # Try to get invite link
                invite_link = "No link available"
                try:
                    # Try to export invite link if bot is admin
                    link = await context.bot.export_chat_invite_link(group_id)
                    invite_link = link
                except:
                    # If can't create link, try to get username
                    if chat.username:
                        invite_link = f"https://t.me/{chat.username}"
                
                groups_info.append({
                    'name': group_name,
                    'id': group_id,
                    'link': invite_link
                })
            except Exception as e:
                logger.error(f"Error getting group info for {group_id_str}: {e}")
                continue
        
        # Check groups from hidden_users
        for group_id in bot_instance.hidden_users.keys():
            if group_id in checked_groups:
                continue
            checked_groups.add(group_id)
            
            try:
                chat = await context.bot.get_chat(group_id)
                
                # Check if bot is still a member
                try:
                    bot_member = await context.bot.get_chat_member(group_id, context.bot.id)
                    if bot_member.status in ['left', 'kicked']:
                        continue
                except:
                    continue
                
                group_name = chat.title or "Unknown Group"
                
                # Try to get invite link
                invite_link = "No link available"
                try:
                    link = await context.bot.export_chat_invite_link(group_id)
                    invite_link = link
                except:
                    if chat.username:
                        invite_link = f"https://t.me/{chat.username}"
                
                groups_info.append({
                    'name': group_name,
                    'id': group_id,
                    'link': invite_link
                })
            except Exception as e:
                logger.error(f"Error getting group info for {group_id}: {e}")
                continue
        
        if not groups_info:
            await update.message.reply_text(
                "⚠️ Bot မည်သည့် group မှာမှ မရှိသေးပါ။\n\n"
                "💡 Bot ကို group များထဲ ထည့်ပါ သို့မဟုတ် `/join` command သုံးပါ။"
            )
            return
        
        # Create response message
        response = "👥 **Bot ရှိတဲ့ Group များ:**\n\n"
        
        for i, group in enumerate(groups_info, 1):
            response += f"{i}. **{group['name']}**\n"
            response += f"   🆔 ID: `{group['id']}`\n"
            response += f"   🔗 Link: {group['link']}\n\n"
        
        response += f"\n📊 Total Groups: {len(groups_info)}"
        
        # If message is too long, split it
        if len(response) > 4000:
            # Send as file
            file_content = "Bot Groups List\n" + "="*50 + "\n\n"
            for i, group in enumerate(groups_info, 1):
                file_content += f"{i}. {group['name']}\n"
                file_content += f"   ID: {group['id']}\n"
                file_content += f"   Link: {group['link']}\n\n"
            
            file_bytes = io.BytesIO(file_content.encode('utf-8'))
            file_bytes.name = 'groups_list.txt'
            
            await update.message.reply_document(
                document=file_bytes,
                filename='groups_list.txt',
                caption=f"👥 **Bot Groups List**\n\n📊 Total: {len(groups_info)} groups",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(response, parse_mode='Markdown')
            
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def send_to_all_groups(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Broadcast message/media to all groups quickly, with forward support"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return

    try:
        replied_msg = update.message.reply_to_message
        reply_mode = replied_msg is not None
        forward_mode = False
        caption_text = None

        if reply_mode:
            if context.args and context.args[0].lower() in {'forward', 'fwd'}:
                forward_mode = True
            elif context.args:
                caption_text = ' '.join(context.args)
        elif not context.args:
            await update.message.reply_text(
                "❌ Broadcast message ထည့်ပါ သို့မဟုတ် message တစ်ခုကို reply လုပ်ပါ။\n\n"
                "✅ Text Mode: /broadcast Hello everyone!\n"
                "✅ Copy Mode: message ကို reply လုပ်ပြီး /broadcast\n"
                "✅ Forward Mode: message ကို reply လုပ်ပြီး /broadcast forward"
            )
            return

        message_text = ' '.join(context.args) if context.args and not forward_mode else None
        all_group_ids = get_all_known_group_ids()

        if not all_group_ids:
            await update.message.reply_text(
                "⚠️ Bot မည်သည့် group မှာမှ မရှိသေးပါ။\n\n"
                "💡 Bot ကို group များထဲ ထည့်ပါ သို့မဟုတ် /join command သုံးပါ။"
            )
            return

        status_msg = await update.message.reply_text(f"🔄 Broadcast စတင်နေပါပြီ... Total groups: {len(all_group_ids)}")
        semaphore = asyncio.Semaphore(8)

        async def send_once(group_id):
            async with semaphore:
                group_name = await get_chat_title_safe(context, group_id)
                try:
                    member = await context.bot.get_chat_member(group_id, context.bot.id)
                    if member.status in ['left', 'kicked']:
                        return {'ok': False, 'group_id': group_id, 'group_name': group_name, 'reason': 'Bot not a member'}
                except Exception as member_error:
                    return {'ok': False, 'group_id': group_id, 'group_name': group_name, 'reason': f'Cannot check membership: {member_error}'}

                try:
                    if reply_mode and replied_msg:
                        if forward_mode:
                            await context.bot.forward_message(
                                chat_id=group_id,
                                from_chat_id=replied_msg.chat_id,
                                message_id=replied_msg.message_id
                            )
                        elif replied_msg.photo:
                            await context.bot.send_photo(chat_id=group_id, photo=replied_msg.photo[-1].file_id, caption=caption_text or replied_msg.caption)
                        elif replied_msg.video:
                            await context.bot.send_video(chat_id=group_id, video=replied_msg.video.file_id, caption=caption_text or replied_msg.caption)
                        elif replied_msg.document:
                            await context.bot.send_document(chat_id=group_id, document=replied_msg.document.file_id, caption=caption_text or replied_msg.caption)
                        elif replied_msg.audio:
                            await context.bot.send_audio(chat_id=group_id, audio=replied_msg.audio.file_id, caption=caption_text or replied_msg.caption)
                        elif replied_msg.voice:
                            await context.bot.send_voice(chat_id=group_id, voice=replied_msg.voice.file_id, caption=caption_text)
                        elif replied_msg.video_note:
                            await context.bot.send_video_note(chat_id=group_id, video_note=replied_msg.video_note.file_id)
                        elif replied_msg.animation:
                            await context.bot.send_animation(chat_id=group_id, animation=replied_msg.animation.file_id, caption=caption_text or replied_msg.caption)
                        elif replied_msg.sticker:
                            await context.bot.send_sticker(chat_id=group_id, sticker=replied_msg.sticker.file_id)
                        elif replied_msg.text:
                            await context.bot.send_message(chat_id=group_id, text=caption_text or replied_msg.text)
                        else:
                            raise Exception('Unsupported message type')
                    else:
                        await context.bot.send_message(chat_id=group_id, text=message_text)

                    return {'ok': True, 'group_id': group_id, 'group_name': group_name}
                except TelegramError as e:
                    retry_after = getattr(e, 'retry_after', None)
                    if retry_after:
                        await asyncio.sleep(retry_after)
                        try:
                            if reply_mode and replied_msg and forward_mode:
                                await context.bot.forward_message(chat_id=group_id, from_chat_id=replied_msg.chat_id, message_id=replied_msg.message_id)
                            elif reply_mode and replied_msg and replied_msg.text and not forward_mode:
                                await context.bot.send_message(chat_id=group_id, text=caption_text or replied_msg.text)
                            elif not reply_mode:
                                await context.bot.send_message(chat_id=group_id, text=message_text)
                            else:
                                raise e
                            return {'ok': True, 'group_id': group_id, 'group_name': group_name}
                        except Exception as retry_error:
                            return {'ok': False, 'group_id': group_id, 'group_name': group_name, 'reason': str(retry_error)}
                    return {'ok': False, 'group_id': group_id, 'group_name': group_name, 'reason': str(e)}
                except Exception as e:
                    return {'ok': False, 'group_id': group_id, 'group_name': group_name, 'reason': str(e)}

        results = await asyncio.gather(*(send_once(group_id) for group_id in all_group_ids))
        success_groups = [result for result in results if result.get('ok')]
        failed_groups = [result for result in results if not result.get('ok')]

        mode_label = 'Forward' if forward_mode else ('Reply Copy' if reply_mode else 'Text')
        report_lines = [
            '📢 Broadcast Report',
            '',
            f'✅ Success: {len(success_groups)}',
            f'❌ Failed: {len(failed_groups)}',
            f'📊 Total: {len(all_group_ids)}',
            f'⚙️ Mode: {mode_label}'
        ]

        if success_groups:
            report_lines.append('')
            report_lines.append('✅ Success groups:')
            for group in success_groups[:10]:
                report_lines.append(f"• {group['group_name']} ({group['group_id']})")
            if len(success_groups) > 10:
                report_lines.append(f"... နှင့် {len(success_groups) - 10} ခု ထပ်")

        if failed_groups:
            report_lines.append('')
            report_lines.append('❌ Failed groups:')
            for group in failed_groups[:10]:
                reason = group.get('reason', 'Unknown error')[:80]
                report_lines.append(f"• {group['group_name']} ({group['group_id']}) -> {reason}")
            if len(failed_groups) > 10:
                report_lines.append(f"... နှင့် {len(failed_groups) - 10} ခု ထပ်")

        report_text = '\n'.join(report_lines)
        if len(report_text) > 3500:
            file_bytes = io.BytesIO(report_text.encode('utf-8'))
            file_bytes.name = 'broadcast_report.txt'
            await status_msg.delete()
            await update.message.reply_document(
                document=file_bytes,
                filename='broadcast_report.txt',
                caption=f"📢 Broadcast ပြီးပါပြီ။ Success {len(success_groups)}/{len(all_group_ids)}"
            )
        else:
            await status_msg.edit_text(report_text)

    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def gban_user_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Globally ban a user from every known group"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် global moderation command ကို သုံးခွင့်မရှိပါ။")
        return

    try:
        target_info = await resolve_target_user_reference(update, context)
    except ValueError as e:
        await update.message.reply_text(f"❌ {e}")
        return

    target_id = target_info['id']
    if target_id == OWNER_ID or target_id in bot_instance.admins or target_id in bot_instance.devs:
        await update.message.reply_text("⛔️ Protected user ကို gban မလုပ်နိုင်ပါ။")
        return

    bot_instance.global_bans[str(target_id)] = make_global_action_entry(target_info, update.effective_user)
    bot_instance.save_global_bans()

    group_ids = get_all_known_group_ids()
    status_msg = await update.message.reply_text(f"🚫 Global ban စတင်နေပါပြီ... Target: {build_global_target_label(target_info)}")
    semaphore = asyncio.Semaphore(8)

    async def worker(group_id):
        async with semaphore:
            group_name = await get_chat_title_safe(context, group_id)
            try:
                await context.bot.ban_chat_member(chat_id=group_id, user_id=target_id)
                await send_global_action_notice(
                    context,
                    group_id,
                    f"🚫 Global Ban Notice\n👤 Target: {build_global_target_label(target_info)}\n🆔 ID: {target_id}\n👮 Action by: {getattr(update.effective_user, 'full_name', None) or update.effective_user.first_name}"
                )
                return {'ok': True, 'group_id': group_id, 'group_name': group_name}
            except Exception as e:
                return {'ok': False, 'group_id': group_id, 'group_name': group_name, 'reason': str(e)}

    results = await asyncio.gather(*(worker(group_id) for group_id in group_ids)) if group_ids else []
    success_groups = [item for item in results if item.get('ok')]
    failed_groups = [item for item in results if not item.get('ok')]

    lines = [
        '🚫 Global Ban Completed',
        f"👤 Target: {build_global_target_label(target_info)}",
        f"🆔 ID: {target_id}",
        f"✅ Banned groups: {len(success_groups)}",
        f"❌ Failed groups: {len(failed_groups)}",
        f"📊 Known groups: {len(group_ids)}"
    ]
    if failed_groups:
        lines.append('')
        lines.append('Failed sample:')
        for item in failed_groups[:8]:
            lines.append(f"• {item['group_name']} -> {item['reason'][:80]}")
    await status_msg.edit_text('\n'.join(lines))


async def ungban_user_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Remove global ban and unban from every known group"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် global moderation command ကို သုံးခွင့်မရှိပါ။")
        return

    try:
        target_info = await resolve_target_user_reference(update, context)
    except ValueError as e:
        await update.message.reply_text(f"❌ {e}")
        return

    target_id = target_info['id']
    bot_instance.global_bans.pop(str(target_id), None)
    bot_instance.save_global_bans()

    group_ids = get_all_known_group_ids()
    status_msg = await update.message.reply_text(f"♻️ Global unban စတင်နေပါပြီ... Target ID: {target_id}")
    semaphore = asyncio.Semaphore(8)

    async def worker(group_id):
        async with semaphore:
            group_name = await get_chat_title_safe(context, group_id)
            try:
                await context.bot.unban_chat_member(chat_id=group_id, user_id=target_id)
                await send_global_action_notice(
                    context,
                    group_id,
                    f"♻️ Global Unban Notice\n👤 Target: {build_global_target_label(target_info)}\n🆔 ID: {target_id}\n👮 Action by: {getattr(update.effective_user, 'full_name', None) or update.effective_user.first_name}"
                )
                return {'ok': True, 'group_id': group_id, 'group_name': group_name}
            except Exception as e:
                return {'ok': False, 'group_id': group_id, 'group_name': group_name, 'reason': str(e)}

    results = await asyncio.gather(*(worker(group_id) for group_id in group_ids)) if group_ids else []
    success_groups = [item for item in results if item.get('ok')]
    failed_groups = [item for item in results if not item.get('ok')]

    lines = [
        '♻️ Global Unban Completed',
        f"👤 Target: {build_global_target_label(target_info)}",
        f"🆔 ID: {target_id}",
        f"✅ Unbanned groups: {len(success_groups)}",
        f"❌ Failed groups: {len(failed_groups)}",
        f"📊 Known groups: {len(group_ids)}"
    ]
    if failed_groups:
        lines.append('')
        lines.append('Failed sample:')
        for item in failed_groups[:8]:
            lines.append(f"• {item['group_name']} -> {item['reason'][:80]}")
    await status_msg.edit_text('\n'.join(lines))


async def gmute_user_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Globally mute a user in every group"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် global moderation command ကို သုံးခွင့်မရှိပါ။")
        return

    try:
        target_info = await resolve_target_user_reference(update, context)
    except ValueError as e:
        await update.message.reply_text(f"❌ {e}")
        return

    target_id = target_info['id']
    if target_id == OWNER_ID or target_id in bot_instance.admins or target_id in bot_instance.devs:
        await update.message.reply_text("⛔️ Protected user ကို gmute မလုပ်နိုင်ပါ။")
        return

    bot_instance.global_mutes[str(target_id)] = make_global_action_entry(target_info, update.effective_user)
    bot_instance.save_global_mutes()

    notice_results = await notify_all_groups_about_action(
        context,
        f"🔇 Global Mute Notice\n👤 Target: {build_global_target_label(target_info)}\n🆔 ID: {target_id}\n👮 Action by: {getattr(update.effective_user, 'full_name', None) or update.effective_user.first_name}\nℹ️ ဒီ user စာရေးလိုက်တိုင်း message auto delete လုပ်ပြီး notice ပြသပါမယ်။"
    )
    notified = len([item for item in notice_results if item.get('ok')]) if notice_results else 0

    await update.message.reply_text(
        f"🔇 Global mute ပြီးပါပြီ။\n👤 Target: {build_global_target_label(target_info)}\n🆔 ID: {target_id}\n📢 Notice sent groups: {notified}/{len(get_all_known_group_ids())}"
    )


async def ungmute_user_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Remove global mute from a user"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် global moderation command ကို သုံးခွင့်မရှိပါ။")
        return

    try:
        target_info = await resolve_target_user_reference(update, context)
    except ValueError as e:
        await update.message.reply_text(f"❌ {e}")
        return

    target_id = target_info['id']
    bot_instance.global_mutes.pop(str(target_id), None)
    bot_instance.save_global_mutes()

    notice_results = await notify_all_groups_about_action(
        context,
        f"🔈 Global Unmute Notice\n👤 Target: {build_global_target_label(target_info)}\n🆔 ID: {target_id}\n👮 Action by: {getattr(update.effective_user, 'full_name', None) or update.effective_user.first_name}"
    )
    notified = len([item for item in notice_results if item.get('ok')]) if notice_results else 0

    await update.message.reply_text(
        f"🔈 Global unmute ပြီးပါပြီ။\n👤 Target: {build_global_target_label(target_info)}\n🆔 ID: {target_id}\n📢 Notice sent groups: {notified}/{len(get_all_known_group_ids())}"
    )


async def spam_user(update: Update, context: ContextTypes.DEFAULT_TYPE):


    """Spam user in group with mention"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return
    
    if not bot_instance.messages:
        await update.message.reply_text("⚠️ Spam message များမရှိသေးပါ။ `/addmg` နဲ့ ထည့်ပါ။")
        return
    
    try:
        if not context.args:
            await update.message.reply_text(
                "❌ Format မှားနေပါသည်။\n"
                "✅ Example: `/spm @username` or `/spm 123456789` or `/spm reply`"
            )
            return
        
        target = context.args[0]
        
        # Handle 'reply' mode
        if target.lower() == 'reply':
            if not update.message.reply_to_message:
                await update.message.reply_text("❌ Message တစ်ခုကို reply လုပ်ပါ။")
                return
            target_user_id = update.message.reply_to_message.from_user.id
            target_username = update.message.reply_to_message.from_user.username
            target_first_name = update.message.reply_to_message.from_user.first_name or ""
        # Handle username
        elif target.startswith('@'):
            username = target[1:]
            # Try to get user from cache
            if username in bot_instance.username_cache:
                target_user_id = bot_instance.username_cache[username]
                target_username = username
                target_first_name = ""
            else:
                await update.message.reply_text(
                    f"❌ @{username} ကို ရှာမတွေ့ပါ။\n"
                    f"💡 User ID သုံးပါ သို့မဟုတ် message ကို reply လုပ်ပါ"
                )
                return
        # Handle user_id
        else:
            target_user_id = int(target)
            target_username = None
            target_first_name = ""
        
        group_id = update.effective_chat.id
        
        # Check if spam is already running
        if group_id not in bot_instance.group_spam_tasks:
            bot_instance.group_spam_tasks[group_id] = {}
        
        if target_user_id in bot_instance.group_spam_tasks[group_id]:
            await update.message.reply_text(
                f"⚠️ User `{target_user_id}` ကို spam ပို့နေပြီးသားပါ။",
                parse_mode='Markdown'
            )
            return
        
        # Start spam task with mention
        async def spam_task():
            message_count = 0
            try:
                while True:
                    if target_user_id not in bot_instance.group_spam_tasks.get(group_id, {}):
                        break
                    
                    message = random.choice(bot_instance.messages)
                    
                    # Create mention text
                    try:
                        # Try to get user info from Telegram
                        try:
                            chat_member = await context.bot.get_chat_member(group_id, target_user_id)
                            mention_name = chat_member.user.first_name or f"User{target_user_id}"
                        except:
                            mention_name = target_first_name or f"User{target_user_id}"
                        
                        # Send with mention using markdown
                        mention_text = f"[{mention_name}](tg://user?id={target_user_id})"
                        full_message = f"{mention_text} {message}"
                        
                        await context.bot.send_message(
                            chat_id=group_id,
                            text=full_message,
                            parse_mode='Markdown'
                        )
                        message_count += 1
                        logger.info(f"✅ Spam message {message_count} sent to user {target_user_id} in group {group_id}")
                    except Exception as e:
                        logger.error(f"Spam mention error: {e}")
                        # Fallback without mention
                        try:
                            await context.bot.send_message(
                                chat_id=group_id,
                                text=message
                            )
                            message_count += 1
                            logger.info(f"✅ Spam message {message_count} sent (fallback) to user {target_user_id}")
                        except Exception as e2:
                            logger.error(f"Spam fallback error: {e2}")
                    
                    await asyncio.sleep(1)  # 1 second delay
            except asyncio.CancelledError:
                logger.info(f"🛑 Spam task cancelled for user {target_user_id} after {message_count} messages")
            except Exception as e:
                logger.error(f"Spam task error: {e}")
        
        # Create and store task
        task = asyncio.create_task(spam_task())
        bot_instance.group_spam_tasks[group_id][target_user_id] = task
        
        await update.message.reply_text(
            f"✅ Spam စတင်ပြီးပါပြီ!\n\n"
            f"👤 Target: `{target_user_id}`\n"
            f"📊 Messages: {len(bot_instance.messages)}\n"
            f"🛑 ရပ်ရန်: `/stopspm {target_user_id}` or `/stopspm reply`",
            parse_mode='Markdown'
        )
    except ValueError:
        await update.message.reply_text("❌ User ID မှားနေပါသည်။")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def stop_spam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Stop spam for user"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return
    
    try:
        if not context.args:
            await update.message.reply_text(
                "❌ Format မှားနေပါသည်။\n"
                "✅ Example: `/stopspm 123456789` or `/stopspm reply`"
            )
            return
        
        target = context.args[0]
        group_id = update.effective_chat.id
        
        # Handle 'reply' mode
        if target.lower() == 'reply':
            if not update.message.reply_to_message:
                await update.message.reply_text("❌ Message တစ်ခုကို reply လုပ်ပါ။")
                return
            target_user_id = update.message.reply_to_message.from_user.id
        else:
            target_user_id = int(target)
        
        # Stop spam task
        if group_id in bot_instance.group_spam_tasks:
            if target_user_id in bot_instance.group_spam_tasks[group_id]:
                task = bot_instance.group_spam_tasks[group_id][target_user_id]
                task.cancel()
                del bot_instance.group_spam_tasks[group_id][target_user_id]
                
                await update.message.reply_text(
                    f"🛑 Spam ရပ်ပြီးပါပြီ!\n\n"
                    f"👤 User: `{target_user_id}`",
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text(
                    f"⚠️ User `{target_user_id}` ကို spam မပို့နေပါ။",
                    parse_mode='Markdown'
                )
        else:
            await update.message.reply_text("⚠️ Spam task များမရှိပါ။")
    except ValueError:
        await update.message.reply_text("❌ User ID မှားနေပါသည်။")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

# ============= HIDE USER FEATURE =============

async def hide_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Hide user messages (auto delete)"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return
    
    if not update.message.reply_to_message:
        await update.message.reply_text("❌ User message တစ်ခုကို reply လုပ်ပါ။")
        return
    
    try:
        target_user_id = update.message.reply_to_message.from_user.id
        group_id = update.effective_chat.id
        
        # Create group-specific hidden users list
        if group_id not in bot_instance.hidden_users:
            bot_instance.hidden_users[group_id] = []
        
        # Add user to hidden list if not already there
        if target_user_id not in bot_instance.hidden_users[group_id]:
            bot_instance.hidden_users[group_id].append(target_user_id)
            bot_instance.save_hidden_users()
            
            await backup_to_channel(context)
            
            user_name = update.message.reply_to_message.from_user.first_name or f"User {target_user_id}"
            await update.message.reply_text(
                f"✅ User hide လုပ်ပြီးပါပြီ!\n\n"
                f"👤 User: {user_name}\n"
                f"🆔 ID: `{target_user_id}`\n\n"
                f"🗑 အခုကစပြီး {user_name} ရဲ့ message တိုင်းကို auto delete လုပ်ပါမယ်။\n"
                f"🔄 Unhide ပြန်လုပ်ရန်: User message ကို reply လုပ်ပြီး `/unhide`",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                f"⚠️ User `{target_user_id}` ကို hide လုပ်ပြီးသားပါ။",
                parse_mode='Markdown'
            )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def unhide_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Unhide user messages"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return
    
    if not update.message.reply_to_message:
        await update.message.reply_text("❌ User message တစ်ခုကို reply လုပ်ပါ။")
        return
    
    try:
        target_user_id = update.message.reply_to_message.from_user.id
        group_id = update.effective_chat.id
        
        # Check if user is in hidden list
        if group_id in bot_instance.hidden_users and target_user_id in bot_instance.hidden_users[group_id]:
            bot_instance.hidden_users[group_id].remove(target_user_id)
            
            # Clean up empty group entries
            if not bot_instance.hidden_users[group_id]:
                del bot_instance.hidden_users[group_id]
            
            bot_instance.save_hidden_users()
            
            await backup_to_channel(context)
            
            user_name = update.message.reply_to_message.from_user.first_name or f"User {target_user_id}"
            await update.message.reply_text(
                f"✅ User unhide လုပ်ပြီးပါပြီ!\n\n"
                f"👤 User: {user_name}\n"
                f"🆔 ID: `{target_user_id}`\n\n"
                f"📝 အခုကစပြီး {user_name} ရဲ့ message တွေကို delete မလုပ်တော့ပါဘူး။",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                f"⚠️ User `{target_user_id}` ကို hide မလုပ်ထားပါ။",
                parse_mode='Markdown'
            )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def list_hidden_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all hidden users in current group"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return
    
    group_id = update.effective_chat.id
    
    if group_id not in bot_instance.hidden_users or not bot_instance.hidden_users[group_id]:
        await update.message.reply_text("⚠️ Hidden user များမရှိသေးပါ။")
        return
    
    hidden_list = "🙈 **Hidden Users List:**\n\n"
    for i, user_id in enumerate(bot_instance.hidden_users[group_id], 1):
        try:
            chat_member = await context.bot.get_chat_member(group_id, user_id)
            user_name = chat_member.user.first_name or f"User {user_id}"
            hidden_list += f"{i}. {user_name} (`{user_id}`)\n"
        except:
            hidden_list += f"{i}. User `{user_id}`\n"
    
    hidden_list += f"\n📊 Total: {len(bot_instance.hidden_users[group_id])} hidden users"
    
    await update.message.reply_text(hidden_list, parse_mode='Markdown')

def prune_assistant_panel_context():
    """Remove expired inline panel context entries"""
    now_ts = datetime.now(timezone.utc).timestamp()
    panel_context = getattr(bot_instance, 'assistant_panel_context', {})
    expired_keys = []
    for key, entry in panel_context.items():
        if not isinstance(entry, dict):
            expired_keys.append(key)
            continue
        created_at = float(entry.get('created_at', 0) or 0)
        if created_at and (now_ts - created_at) > ASSISTANT_PANEL_CONTEXT_TTL_SECONDS:
            expired_keys.append(key)
    for key in expired_keys:
        panel_context.pop(key, None)


def get_assistant_watch_entry(chat_id: int):
    watch_map = getattr(bot_instance, 'assistant_features', {}).get('watch', {})
    entry = watch_map.get(str(chat_id), {})
    return entry if isinstance(entry, dict) else {}


def set_assistant_watch_entry(chat_id: int, user_id: int, user_label: str):
    bot_instance.assistant_features.setdefault('watch', {})[str(chat_id)] = {
        'enabled': True,
        'user_id': int(user_id),
        'user_label': (user_label or str(user_id))[:128]
    }
    save_assistant_features_data()


def clear_assistant_watch_entry(chat_id: int):
    watch_map = bot_instance.assistant_features.setdefault('watch', {})
    if str(chat_id) in watch_map:
        watch_map.pop(str(chat_id), None)
        save_assistant_features_data()


async def ensure_assistant_client_connected():
    """Create assistant client on demand if a saved session exists"""
    if bot_instance.assistant_client and bot_instance.assistant_client.is_connected():
        return bot_instance.assistant_client

    if not bot_instance.assistant_session or not bot_instance.assistant_session.get('connected'):
        return None

    client = TelegramClient(
        StringSession(bot_instance.assistant_session['session']),
        bot_instance.assistant_session['api_id'],
        bot_instance.assistant_session['api_hash']
    )
    await client.connect()
    bot_instance.assistant_client = client
    await setup_assistant_handlers()
    return client


async def can_use_assistant_control(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Allow sudo users and real group admins to control assistant shortcuts"""
    user = update.effective_user
    chat = update.effective_chat

    if not user:
        return False
    if bot_instance.is_admin(user.id):
        return True
    if not chat or chat.type not in [Chat.GROUP, Chat.SUPERGROUP]:
        return False
    return await is_group_admin_user(context, chat.id, user.id)


async def require_assistant_for_command(update: Update):
    client = await ensure_assistant_client_connected()
    if client:
        return client
    await update.message.reply_text(
        "❌ Assistant account မချိတ်ရှိသေးပါ။\n\n💡 `/add_ast` command နဲ့ assistant ချိတ်ပါ။",
        parse_mode='Markdown'
    )
    return None


def extract_first_url(text_value: str) -> str:
    match = re.search(r'https?://\S+|t\.me/\S+', text_value or '', re.IGNORECASE)
    if not match:
        return ''
    url = match.group(0).strip(")>,]\"'")
    if url.startswith('t.me/'):
        url = 'https://' + url
    return url


async def assistant_send_text_action(chat_id: int, text_value: str):
    client = await ensure_assistant_client_connected()
    if not client:
        raise ValueError('Assistant account မချိတ်ရသေးပါ။')
    await client.send_message(chat_id, text_value)


async def assistant_react_action(chat_id: int, message_id: int, emoji: str):
    client = await ensure_assistant_client_connected()
    if not client:
        raise ValueError('Assistant account မချိတ်ရသေးပါ။')
    peer = await client.get_entity(chat_id)
    await client(functions.messages.SendReactionRequest(
        peer=peer,
        msg_id=message_id,
        reaction=[types.ReactionEmoji(emoticon=emoji)],
        big=False,
        add_to_recent=True
    ))


def extract_invite_hash(link_value: str) -> str:
    text_value = (link_value or '').strip()
    for pattern in [r't\.me/\+([A-Za-z0-9_-]+)', r't\.me/joinchat/([A-Za-z0-9_-]+)']:
        match = re.search(pattern, text_value, re.IGNORECASE)
        if match:
            return match.group(1)
    return ''


async def assistant_join_link_action(link_value: str):
    client = await ensure_assistant_client_connected()
    if not client:
        raise ValueError('Assistant account မချိတ်ရသေးပါ။')

    link_value = (link_value or '').strip()
    invite_hash = extract_invite_hash(link_value)
    if invite_hash:
        try:
            await client(functions.messages.ImportChatInviteRequest(invite_hash))
        except Exception as exc:
            if 'ALREADY' not in str(exc).upper():
                raise
        return

    target = link_value
    if 't.me/' in target:
        target = target.rstrip('/').split('/')[-1]
    entity = await client.get_entity(target)
    try:
        await client(functions.channels.JoinChannelRequest(entity))
    except Exception as exc:
        if 'ALREADY' not in str(exc).upper():
            raise


async def assistant_typing_action(chat_id: int, seconds: int):
    client = await ensure_assistant_client_connected()
    if not client:
        raise ValueError('Assistant account မချိတ်ရသေးပါ။')
    seconds = max(1, min(int(seconds), 30))
    entity = await client.get_entity(chat_id)
    async with client.action(entity, 'typing'):
        await asyncio.sleep(seconds)


async def assistant_online_action(enabled: bool):
    client = await ensure_assistant_client_connected()
    if not client:
        raise ValueError('Assistant account မချိတ်ရသေးပါ။')
    await client(functions.account.UpdateStatusRequest(offline=not bool(enabled)))
    bot_instance.assistant_features['online'] = bool(enabled)
    save_assistant_features_data()


async def assistant_join_vc_action(chat_id: int):
    client = await ensure_assistant_client_connected()
    if not client:
        raise ValueError('Assistant account မချိတ်ရသေးပါ။')

    entity = await client.get_entity(chat_id)
    call = None
    if isinstance(entity, types.Channel):
        full_info = await client(functions.channels.GetFullChannelRequest(entity))
        call = getattr(full_info.full_chat, 'call', None)
    else:
        full_info = await client(functions.messages.GetFullChatRequest(entity.id))
        call = getattr(full_info.full_chat, 'call', None)

    if not call:
        raise ValueError('ဒီ group မှာ active voice chat မရှိသေးပါ။')

    await client(functions.phone.JoinGroupCallRequest(
        call=call,
        join_as=types.InputPeerSelf(),
        params=types.DataJSON(data=json.dumps({
            'muted': True,
            'video_stopped': True
        })),
        muted=True,
        video_stopped=True
    ))


async def assistant_resolve_target_entity(raw_value):
    client = await ensure_assistant_client_connected()
    if not client:
        raise ValueError('Assistant account မချိတ်ရသေးပါ။')
    if raw_value in (None, ''):
        raise ValueError('Target user မတွေ့ပါ။')
    return await client.get_entity(raw_value)


async def assistant_clone_profile_action(target_ref):
    client = await ensure_assistant_client_connected()
    if not client:
        raise ValueError('Assistant account မချိတ်ရသေးပါ။')

    entity = await assistant_resolve_target_entity(target_ref)
    full_info = await client(functions.users.GetFullUserRequest(entity))
    target_user = full_info.users[0] if getattr(full_info, 'users', None) else entity

    first_name = (getattr(target_user, 'first_name', None) or getattr(target_user, 'username', None) or 'Assistant')[:64]
    last_name = (getattr(target_user, 'last_name', None) or '')[:64]
    about = (getattr(full_info.full_user, 'about', None) or '')[:70]

    await client(functions.account.UpdateProfileRequest(
        first_name=first_name,
        last_name=last_name,
        about=about
    ))

    photo_status = 'No profile photo'
    temp_path = None
    try:
        temp_path = os.path.join(tempfile.gettempdir(), f'assistant_clone_{getattr(target_user, "id", "user")}.jpg')
        downloaded = await client.download_profile_photo(target_user, file=temp_path)
        if downloaded and os.path.exists(downloaded):
            uploaded = await client.upload_file(downloaded)
            await client(functions.photos.UploadProfilePhotoRequest(file=uploaded))
            photo_status = 'Profile photo copied'
    except Exception as photo_error:
        photo_status = f'Photo skipped: {photo_error}'
    finally:
        try:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
        except OSError:
            pass

    return {
        'name': first_name if not last_name else f'{first_name} {last_name}'.strip(),
        'about': about or 'No bio/about',
        'photo_status': photo_status
    }


async def assistant_send_roast_action(chat_id: int, target_name: str, target_id=None, reply_to_message_id=None):
    client = await ensure_assistant_client_connected()
    if not client:
        raise ValueError('Assistant account မချိတ်ရသေးပါ။')
    roast_text = random.choice(ASSISTANT_ROAST_MESSAGES)
    prefix = target_name or (f'User {target_id}' if target_id else 'User')
    await client.send_message(chat_id, f'{prefix} — {roast_text}', reply_to=reply_to_message_id)


async def assistant_resolve_command_target(update: Update, context: ContextTypes.DEFAULT_TYPE, start_index: int = 1):
    replied = update.effective_message.reply_to_message if update.effective_message else None
    if replied and replied.from_user:
        target_user = replied.from_user
        return {
            'id': target_user.id,
            'name': getattr(target_user, 'full_name', None) or target_user.first_name or str(target_user.id),
            'username': getattr(target_user, 'username', None),
            'reply_message_id': replied.message_id,
            'entity_ref': target_user.id
        }

    if len(context.args) <= start_index:
        raise ValueError('Reply user သို့မဟုတ် username ထည့်ပါ။')

    raw_target = context.args[start_index].strip()
    entity = await assistant_resolve_target_entity(raw_target)
    return {
        'id': getattr(entity, 'id', None),
        'name': getattr(entity, 'first_name', None) or getattr(entity, 'title', None) or getattr(entity, 'username', None) or raw_target,
        'username': getattr(entity, 'username', None),
        'reply_message_id': None,
        'entity_ref': getattr(entity, 'id', None) or raw_target
    }


def build_assistant_panel_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton('Send Msg', callback_data='assp:send'),
            InlineKeyboardButton('Typing 5s', callback_data='assp:typing5')
        ],
        [
            InlineKeyboardButton('Online ON', callback_data='assp:online_on'),
            InlineKeyboardButton('Online OFF', callback_data='assp:online_off')
        ],
        [
            InlineKeyboardButton('Join Link', callback_data='assp:joinlink'),
            InlineKeyboardButton('VC Join', callback_data='assp:vcjoin')
        ],
        [
            InlineKeyboardButton('Clone User', callback_data='assp:clone'),
            InlineKeyboardButton('Roast User', callback_data='assp:roast')
        ],
        [
            InlineKeyboardButton('Protect ON', callback_data='assp:protect_on'),
            InlineKeyboardButton('Protect OFF', callback_data='assp:protect_off')
        ],
        [
            InlineKeyboardButton('Watch User', callback_data='assp:watch'),
            InlineKeyboardButton('Watch OFF', callback_data='assp:watch_off')
        ]
    ])


async def font_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_user or update.effective_user.id != OWNER_ID:
        if update.effective_chat:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text='⛔️ ဒီ command ကို Owner တစ်ယောက်တည်းပဲ သုံးနိုင်ပါတယ်။',
                reply_to_message_id=update.effective_message.message_id if update.effective_message else None
            )
        return
    if not update.effective_chat:
        return
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=build_font_panel_text(0),
        reply_to_message_id=update.effective_message.message_id if update.effective_message else None,
        reply_markup=build_font_panel_keyboard(0),
        _font_style_bypass=True
    )


async def handle_font_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    if not update.effective_user or update.effective_user.id != OWNER_ID:
        await query.answer('⛔️ Owner only.', show_alert=True)
        return

    data = (query.data or '').split(':')
    action = data[1] if len(data) > 1 else ''
    page = 0
    if len(data) > 2:
        try:
            page = max(0, int(data[-1]))
        except (TypeError, ValueError):
            page = 0

    if action == 'page':
        await query.answer()
        new_page = 0
        if len(data) > 2:
            try:
                new_page = max(0, int(data[2]))
            except (TypeError, ValueError):
                new_page = 0
        await context.bot.edit_message_text(
            chat_id=query.message.chat_id,
            message_id=query.message.message_id,
            text=build_font_panel_text(new_page),
            reply_markup=build_font_panel_keyboard(new_page),
            _font_style_bypass=True
        )
        return

    if action == 'set':
        style_id = DEFAULT_FONT_STYLE_ID
        if len(data) > 2:
            style_id = sanitize_font_style_id(data[2])
        saved_id = set_selected_font_style(style_id)
        await query.answer(f'✅ Font #{saved_id} saved.', show_alert=False)
        await context.bot.edit_message_text(
            chat_id=query.message.chat_id,
            message_id=query.message.message_id,
            text=build_font_panel_text(page),
            reply_markup=build_font_panel_keyboard(page),
            _font_style_bypass=True
        )
        return

    if action == 'random':
        random_style_id = pick_random_font_style_id()
        saved_id = set_selected_font_style(random_style_id)
        random_page = (sorted(FONT_STYLE_PREVIEWS.keys()).index(saved_id)) // FONT_STYLE_PAGE_SIZE
        await query.answer(f'🎲 Random font #{saved_id} saved.', show_alert=False)
        await context.bot.edit_message_text(
            chat_id=query.message.chat_id,
            message_id=query.message.message_id,
            text=build_font_panel_text(random_page),
            reply_markup=build_font_panel_keyboard(random_page),
            _font_style_bypass=True
        )
        return

    if action == 'close':
        await query.answer('Closed', show_alert=False)
        current_id = get_selected_font_style_id()
        current_preview = get_selected_font_preview()
        summary = '❌ Font panel closed.\n'
        if current_id == DEFAULT_FONT_STYLE_ID:
            summary += 'Saved font: Default'
        else:
            summary += f'Saved font: #{current_id}  {current_preview}'
        await context.bot.edit_message_text(
            chat_id=query.message.chat_id,
            message_id=query.message.message_id,
            text=summary,
            _font_style_bypass=True
        )
        return

    await query.answer()



async def assistant_control_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Sub-command controller for assistant shortcuts"""
    if not await can_use_assistant_control(update, context):
        await update.message.reply_text('⛔️ ဒီ command ကို admin တွေသာ သုံးနိုင်ပါတယ်။')
        return

    client = await require_assistant_for_command(update)
    if not client:
        return

    if not context.args:
        await update.message.reply_text(
            '📋 /ass commands\n\n'
            '• /ass send <text>\n'
            '• Reply + /ass react 😂\n'
            '• /ass joinlink <link>\n'
            '• /ass vcjoin\n'
            '• /ass online on|off\n'
            '• /ass typing 5\n'
            '• Reply user or /ass clone @username\n'
            '• Reply user or /ass roast @username\n'
            '• /ass protect on|off\n'
            '• Reply user or /ass watch @username\n'
            '• /ass watch off',
            parse_mode='Markdown'
        )
        return

    subcommand = context.args[0].lower().strip()

    try:
        if subcommand == 'send':
            send_text = ' '.join(context.args[1:]).strip()
            if not send_text and update.effective_message.reply_to_message:
                send_text = (update.effective_message.reply_to_message.text or update.effective_message.reply_to_message.caption or '').strip()
            if not send_text:
                raise ValueError('ပို့မယ့် text ထည့်ပါ။')
            await assistant_send_text_action(update.effective_chat.id, send_text)
            await update.message.reply_text('✅ Assistant account က message ပို့ပြီးပါပြီ။')
            return

        if subcommand == 'react':
            replied = update.effective_message.reply_to_message
            if not replied:
                raise ValueError('React ပေးမယ့် message ကို reply လုပ်ပါ။')
            emoji = context.args[1].strip() if len(context.args) > 1 else ''
            if not emoji:
                raise ValueError('Emoji ထည့်ပါ။')
            await assistant_react_action(update.effective_chat.id, replied.message_id, emoji)
            await update.message.reply_text(f'✅ Assistant react ပေးပြီးပါပြီ: {emoji}')
            return

        if subcommand == 'joinlink':
            link_value = ' '.join(context.args[1:]).strip()
            if not link_value and update.effective_message.reply_to_message:
                link_value = extract_first_url(update.effective_message.reply_to_message.text or update.effective_message.reply_to_message.caption or '')
            if not link_value:
                raise ValueError('Invite link ထည့်ပါ။')
            await assistant_join_link_action(link_value)
            await update.message.reply_text('✅ Assistant account က link နဲ့ join လုပ်ပြီးပါပြီ။')
            return

        if subcommand == 'vcjoin':
            if not is_group_chat(update):
                raise ValueError('ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။')
            await assistant_join_vc_action(update.effective_chat.id)
            await update.message.reply_text('✅ Assistant account က voice chat ကို muted နဲ့ join လုပ်ပြီးပါပြီ။')
            return

        if subcommand == 'online':
            if len(context.args) < 2 or context.args[1].lower() not in {'on', 'off'}:
                raise ValueError('/ass online on သို့မဟုတ် /ass online off ကိုသုံးပါ။')
            enabled = context.args[1].lower() == 'on'
            await assistant_online_action(enabled)
            await update.message.reply_text(f'✅ Assistant online presence {"ON" if enabled else "OFF"} ပြောင်းပြီးပါပြီ။')
            return

        if subcommand == 'typing':
            seconds = int(context.args[1]) if len(context.args) > 1 else 5
            await assistant_typing_action(update.effective_chat.id, seconds)
            await update.message.reply_text(f'✅ Assistant typing... {max(1, min(seconds, 30))} seconds ပြပြီးပါပြီ။')
            return

        if subcommand == 'clone':
            target = await assistant_resolve_command_target(update, context, 1)
            clone_result = await assistant_clone_profile_action(target['entity_ref'])
            await update.message.reply_text(
                '✅ Assistant profile clone လုပ်ပြီးပါပြီ။\n\n'
                f"👤 Name: {clone_result['name']}\n"
                f"📝 Bio: {clone_result['about']}\n"
                f"🖼 {clone_result['photo_status']}"
            )
            return

        if subcommand == 'roast':
            target = await assistant_resolve_command_target(update, context, 1)
            await assistant_send_roast_action(
                update.effective_chat.id,
                target_name=target['name'],
                target_id=target['id'],
                reply_to_message_id=target['reply_message_id']
            )
            await update.message.reply_text('✅ Assistant roast message ပို့ပြီးပါပြီ။')
            return

        if subcommand == 'protect':
            if len(context.args) < 2 or context.args[1].lower() not in {'on', 'off'}:
                raise ValueError('/ass protect on သို့မဟုတ် /ass protect off ကိုသုံးပါ။')
            enabled = context.args[1].lower() == 'on'
            bot_instance.assistant_features['protect'] = enabled
            save_assistant_features_data()
            await update.message.reply_text(f'✅ Assistant protect mode {"ON" if enabled else "OFF"} ပြောင်းပြီးပါပြီ။')
            return

        if subcommand == 'watch':
            if len(context.args) > 1 and context.args[1].lower() == 'off':
                clear_assistant_watch_entry(update.effective_chat.id)
                await update.message.reply_text('✅ ဒီ group အတွက် watch mode ပိတ်ပြီးပါပြီ။')
                return
            target = await assistant_resolve_command_target(update, context, 1)
            set_assistant_watch_entry(update.effective_chat.id, target['id'], target['name'])
            await update.message.reply_text(
                f"✅ Assistant watch mode ဖွင့်ပြီးပါပြီ။\n👀 Target: {target['name']}"
            )
            return

        raise ValueError('မသိသော subcommand ဖြစ်ပါတယ်။')

    except Exception as exc:
        await update.message.reply_text(f'❌ {str(exc)}')


async def assistant_panel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show inline control panel for assistant shortcuts"""
    if not await can_use_assistant_control(update, context):
        await update.message.reply_text('⛔️ ဒီ command ကို admin တွေသာ သုံးနိုင်ပါတယ်။')
        return

    client = await require_assistant_for_command(update)
    if not client:
        return

    prune_assistant_panel_context()
    replied = update.effective_message.reply_to_message if update.effective_message else None
    source_text = ' '.join(context.args).strip()
    if replied and not source_text:
        source_text = (replied.text or replied.caption or '').strip()

    source_user = replied.from_user if replied and replied.from_user else None
    source_data = {
        'created_at': datetime.now(timezone.utc).timestamp(),
        'source_message_id': replied.message_id if replied else 0,
        'source_text': source_text,
        'source_user_id': source_user.id if source_user else 0,
        'source_user_name': (getattr(source_user, 'full_name', None) or getattr(source_user, 'first_name', None) or getattr(source_user, 'username', None) or '') if source_user else ''
    }

    panel_message = await update.message.reply_text(
        '🎛 Assistant Panel\n\n'
        '• Reply message + /asspanel ဆိုရင် Send/Join/Clone/Roast/Watch buttons က reply target ကိုသုံးမယ်\n'
        '• /asspanel <text/link> နဲ့လည်း text သို့ link context ပေးနိုင်တယ်',
        reply_markup=build_assistant_panel_keyboard()
    )
    bot_instance.assistant_panel_context[f'{panel_message.chat_id}:{panel_message.message_id}'] = source_data


async def handle_assistant_panel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Execute inline assistant panel buttons"""
    query = update.callback_query
    if not query or not query.data:
        return

    await query.answer()

    fake_update = update
    if not await can_use_assistant_control(fake_update, context):
        await query.answer('ဒီ action ကို admin တွေသာ အသုံးပြုနိုင်ပါတယ်။', show_alert=True)
        return

    client = await ensure_assistant_client_connected()
    if not client:
        await query.answer('Assistant account မချိတ်ရသေးပါ။', show_alert=True)
        return

    prune_assistant_panel_context()
    action = query.data.split(':', 1)[1]
    panel_key = f'{query.message.chat_id}:{query.message.message_id}'
    panel_context = bot_instance.assistant_panel_context.get(panel_key, {})

    source_text = (panel_context.get('source_text') or '').strip()
    source_message_id = int(panel_context.get('source_message_id') or 0)
    source_user_id = int(panel_context.get('source_user_id') or 0)
    source_user_name = (panel_context.get('source_user_name') or '').strip()

    try:
        if action == 'send':
            if not source_text:
                raise ValueError('Reply message text သို့ /asspanel <text> လိုပါတယ်။')
            await assistant_send_text_action(query.message.chat_id, source_text)
            await query.answer('Assistant message ပို့ပြီးပါပြီ။', show_alert=True)
            return

        if action == 'typing5':
            await assistant_typing_action(query.message.chat_id, 5)
            await query.answer('Typing 5 seconds ပြပြီးပါပြီ။', show_alert=True)
            return

        if action == 'online_on':
            await assistant_online_action(True)
            await query.answer('Online ON ပြောင်းပြီးပါပြီ။', show_alert=True)
            return

        if action == 'online_off':
            await assistant_online_action(False)
            await query.answer('Online OFF ပြောင်းပြီးပါပြီ။', show_alert=True)
            return

        if action == 'joinlink':
            link_value = extract_first_url(source_text)
            if not link_value:
                raise ValueError('Reply message ထဲမှာ link မတွေ့ပါ။')
            await assistant_join_link_action(link_value)
            await query.answer('Link နဲ့ join လုပ်ပြီးပါပြီ။', show_alert=True)
            return

        if action == 'vcjoin':
            await assistant_join_vc_action(query.message.chat_id)
            await query.answer('Voice chat ကို muted နဲ့ join လုပ်ပြီးပါပြီ။', show_alert=True)
            return

        if action == 'clone':
            if not source_user_id:
                raise ValueError('Clone လုပ်ရန် user message ကို reply လုပ်ပြီး /asspanel သုံးပါ။')
            clone_result = await assistant_clone_profile_action(source_user_id)
            await query.message.reply_text(
                '✅ Assistant profile clone လုပ်ပြီးပါပြီ။\n\n'
                f"👤 Name: {clone_result['name']}\n"
                f"📝 Bio: {clone_result['about']}\n"
                f"🖼 {clone_result['photo_status']}"
            )
            return

        if action == 'roast':
            if not source_user_id and not source_user_name:
                raise ValueError('Roast လုပ်ရန် user message ကို reply လုပ်ပြီး /asspanel သုံးပါ။')
            await assistant_send_roast_action(
                query.message.chat_id,
                target_name=source_user_name or f'User {source_user_id}',
                target_id=source_user_id or None,
                reply_to_message_id=source_message_id or None
            )
            await query.answer('Roast message ပို့ပြီးပါပြီ။', show_alert=True)
            return

        if action == 'protect_on':
            bot_instance.assistant_features['protect'] = True
            save_assistant_features_data()
            await query.answer('Protect ON ပြောင်းပြီးပါပြီ။', show_alert=True)
            return

        if action == 'protect_off':
            bot_instance.assistant_features['protect'] = False
            save_assistant_features_data()
            await query.answer('Protect OFF ပြောင်းပြီးပါပြီ။', show_alert=True)
            return

        if action == 'watch':
            if not source_user_id:
                raise ValueError('Watch လုပ်ရန် user message ကို reply လုပ်ပြီး /asspanel သုံးပါ။')
            set_assistant_watch_entry(query.message.chat_id, source_user_id, source_user_name or f'User {source_user_id}')
            await query.answer('Watch mode ON ဖြစ်သွားပါပြီ။', show_alert=True)
            return

        if action == 'watch_off':
            clear_assistant_watch_entry(query.message.chat_id)
            await query.answer('Watch mode OFF ဖြစ်သွားပါပြီ။', show_alert=True)
            return

        raise ValueError('Unknown assistant panel action')

    except Exception as exc:
        await query.answer(str(exc)[:180], show_alert=True)


async def assistant_handle_protect_reply(event, sender, message_text: str) -> bool:
    """Auto defend owner when insult words are detected"""
    if not getattr(bot_instance, 'assistant_features', {}).get('protect'):
        return False
    if not sender or getattr(sender, 'bot', False) or sender.id == OWNER_ID:
        return False

    message_lower = (message_text or '').lower()
    if not any(keyword in message_lower for keyword in ASSISTANT_INSULT_KEYWORDS):
        return False

    owner_targeted = False
    if event.is_reply:
        replied = await event.get_reply_message()
        replied_sender = await replied.get_sender() if replied else None
        if replied_sender and getattr(replied_sender, 'id', None) == OWNER_ID:
            owner_targeted = True

    if not owner_targeted and any(owner_ref in message_lower for owner_ref in ASSISTANT_OWNER_REFERENCE_KEYWORDS):
        owner_targeted = True

    if not owner_targeted:
        return False

    cooldown_key = f'{event.chat_id}:{sender.id}'
    now_ts = datetime.now(timezone.utc).timestamp()
    last_ts = float(bot_instance.assistant_protect_cooldowns.get(cooldown_key, 0) or 0)
    if (now_ts - last_ts) < 8:
        return False

    bot_instance.assistant_protect_cooldowns[cooldown_key] = now_ts
    sender_name = getattr(sender, 'first_name', None) or getattr(sender, 'username', None) or str(sender.id)
    await event.reply(random.choice(ASSISTANT_DEFENSE_MESSAGES).format(name=sender_name))
    return True


async def assistant_handle_watch_reply(event, sender, message_text: str):
    """Random react/reply/typing when watched user sends messages"""
    if not sender or getattr(sender, 'bot', False):
        return

    entry = get_assistant_watch_entry(event.chat_id)
    if not entry.get('enabled') or int(entry.get('user_id') or 0) != sender.id:
        return

    cooldown_key = f'{event.chat_id}:{sender.id}'
    now_ts = datetime.now(timezone.utc).timestamp()
    last_ts = float(bot_instance.assistant_watch_cooldowns.get(cooldown_key, 0) or 0)
    if (now_ts - last_ts) < 4:
        return

    reacted = False
    if random.random() < 0.45:
        try:
            await assistant_react_action(event.chat_id, event.message.id, random.choice(ASSISTANT_WATCH_REACTION_EMOJIS))
            reacted = True
        except Exception:
            reacted = False

    if random.random() < 0.22:
        try:
            await assistant_typing_action(event.chat_id, random.randint(2, 4))
        except Exception:
            pass

    if random.random() < 0.28:
        reply_text = random.choice(ASSISTANT_WATCH_REPLY_TEMPLATES)
        if message_text and len(message_text) <= 18 and random.random() < 0.35:
            reply_text = f'{message_text[:18]} 👀'
        await event.reply(reply_text)
        bot_instance.assistant_watch_cooldowns[cooldown_key] = now_ts
        return

    if reacted:
        bot_instance.assistant_watch_cooldowns[cooldown_key] = now_ts


# ============= ASSISTANT ACCOUNT FEATURE =============

async def add_assistant(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start assistant account connection process"""
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("⛔️ Owner ပဲ assistant ချိတ်နိုင်ပါတယ်။")
        return
    
    await update.message.reply_text(
        "🤖 **Telegram Assistant Account ချိတ်ဆက်ခြင်း**\n\n"
        "📱 Phone number ကို international format နဲ့ ပို့ပါ။\n"
        "✅ Example: `+959123456789`\n\n"
        "⚠️ ဒါက သင့် Telegram account ရဲ့ phone number ဖြစ်ပါတယ်။",
        parse_mode='Markdown'
    )
    
    bot_instance.waiting_for_assistant_setup[update.effective_user.id] = {'step': 'phone'}

async def disconnect_assistant(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Disconnect assistant account"""
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("⛔️ Owner ပဲ assistant disconnect လုပ်နိုင်ပါတယ်။")
        return
    
    try:
        if bot_instance.assistant_client:
            await bot_instance.assistant_client.disconnect()
            bot_instance.assistant_client = None
        
        bot_instance.assistant_session = {}
        bot_instance.save_assistant_session()
        
        await backup_to_channel(context)
        
        await update.message.reply_text(
            "✅ Assistant account disconnect လုပ်ပြီးပါပြီ!\n\n"
            "🔄 ပြန်ချိတ်ရန်: `/add_ast`"
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def assistant_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Check assistant status"""
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("⛔️ Owner ပဲ assistant status ကြည့်နိုင်ပါတယ်။")
        return
    
    if bot_instance.assistant_session and bot_instance.assistant_session.get('connected'):
        phone = bot_instance.assistant_session.get('phone', 'Unknown')
        status_text = f"""
📊 **Assistant Status**

✅ Connected

📱 Phone: `{phone}`
🤖 Status: Active
🔄 Filter Status: Active ({len(bot_instance.filters)} filters)
"""
    else:
        status_text = """
📊 **Assistant Status**

❌ Not Connected

💡 `/add_ast` command နဲ့ assistant ချိတ်နိုင်ပါတယ်။
"""
    
    await update.message.reply_text(status_text, parse_mode='Markdown')

async def join_group_with_assistant(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Join group using assistant account"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    if not bot_instance.assistant_session or not bot_instance.assistant_session.get('connected'):
        await update.message.reply_text(
            "❌ Assistant account မချိတ်ရှိသေးပါ။\n\n"
            "💡 `/add_ast` command နဲ့ assistant ချိတ်ပါ။"
        )
        return
    
    if not context.args:
        await update.message.reply_text(
            "❌ Group link ထည့်ပါ။\n"
            "✅ Example: `/join https://t.me/groupname`"
        )
        return
    
    group_link = context.args[0]
    
    try:
        await update.message.reply_text("🔄 Group ကို join လုပ်နေပါသည်...")
        
        # Initialize assistant client if not already connected
        if not bot_instance.assistant_client:
            client = TelegramClient(
                StringSession(bot_instance.assistant_session['session']),
                bot_instance.assistant_session['api_id'],
                bot_instance.assistant_session['api_hash']
            )
            await client.connect()
            bot_instance.assistant_client = client
        
        # Join the group (handle both invite links and username links)
        if 'joinchat' in group_link or '+' in group_link:
            # Invite link
            from telethon.tl.functions.messages import ImportChatInviteRequest
            await bot_instance.assistant_client(ImportChatInviteRequest(group_link.split('/')[-1]))
        else:
            # Username link
            await bot_instance.assistant_client.join_chat(group_link)
        
        await update.message.reply_text(
            f"✅ **Group join လုပ်ပြီးပါပြီ!**\n\n"
            f"🔗 Link: `{group_link}`\n"
            f"📱 Account: `{bot_instance.assistant_session['phone']}`\n\n"
            f"🤖 Assistant က group ထဲမှာ filter တွေကို reply လုပ်ပါမယ်။",
            parse_mode='Markdown'
        )
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}\n\n💡 Link မှားနေခြင်း သို့မဟုတ် permission မရှိခြင်း ဖြစ်နိုင်ပါတယ်။")

async def join_bot_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Assistant account adds main bot to the group and makes it admin"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return
    
    if not bot_instance.assistant_session or not bot_instance.assistant_session.get('connected'):
        await update.message.reply_text(
            "❌ Assistant account မချိတ်ရှိသေးပါ။\n\n"
            "💡 `/add_ast` command နဲ့ assistant ချိတ်ပါ။"
        )
        return
    
    try:
        await update.message.reply_text("🔄 Main bot ကို add လုပ်နေပါသည်...")
        
        # Initialize assistant client if not already connected
        if not bot_instance.assistant_client:
            client = TelegramClient(
                StringSession(bot_instance.assistant_session['session']),
                bot_instance.assistant_session['api_id'],
                bot_instance.assistant_session['api_hash']
            )
            await client.connect()
            bot_instance.assistant_client = client
        
        # Get group entity
        group = await bot_instance.assistant_client.get_entity(update.effective_chat.id)
        
        # Add bot to group
        from telethon.tl.functions.channels import InviteToChannelRequest
        from telethon.tl.functions.messages import AddChatUserRequest
        
        try:
            # For supergroups/channels
            await bot_instance.assistant_client(InviteToChannelRequest(
                group,
                [BOT_USERNAME]
            ))
        except:
            # For regular groups
            await bot_instance.assistant_client(AddChatUserRequest(
                group.id,
                BOT_USERNAME,
                fwd_limit=10
            ))
        
        # Wait a bit for bot to be added
        await asyncio.sleep(2)
        
        # Promote bot to admin
        from telethon.tl.functions.channels import EditAdminRequest
        from telethon.tl.types import ChatAdminRights
        
        bot_user = await bot_instance.assistant_client.get_entity(BOT_USERNAME)
        
        admin_rights = ChatAdminRights(
            change_info=True,
            post_messages=True,
            edit_messages=True,
            delete_messages=True,
            ban_users=True,
            invite_users=True,
            pin_messages=True,
            add_admins=False,
            manage_call=True,
            other=True
        )
        
        await bot_instance.assistant_client(EditAdminRequest(
            group,
            bot_user,
            admin_rights,
            rank="Bot Admin"
        ))
        
        await update.message.reply_text(
            f"✅ **Main bot ကို group မှာ add လုပ်ပြီး admin ပေးပြီးပါပြီ!**\n\n"
            f"🤖 Bot: {BOT_USERNAME}\n"
            f"👑 Admin Rights: Granted\n"
            f"📱 Added by: `{bot_instance.assistant_session['phone']}`",
            parse_mode='Markdown'
        )
        
    except Exception as e:
        await update.message.reply_text(
            f"❌ Error: {str(e)}\n\n"
            f"💡 **Possible reasons:**\n"
            f"• Assistant account သည် group admin မဟုတ်ပါ\n"
            f"• Bot ကို add လုပ်ခွင့် မရှိပါ\n"
            f"• Group settings မှာ bot များကို add လုပ်ခွင့် ပိတ်ထားတယ်"
        )

async def join_ast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Bot adds assistant account to the group and makes it admin"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    if not is_group_chat(update):
        await update.message.reply_text("⚠️ ဒီ command ကို group ထဲမှာပဲ သုံးနိုင်ပါတယ်။")
        return
    
    if not bot_instance.assistant_session or not bot_instance.assistant_session.get('connected'):
        await update.message.reply_text(
            "❌ Assistant account မချိတ်ရှိသေးပါ။\n\n"
            "💡 `/add_ast` command နဲ့ assistant ချိတ်ပါ။"
        )
        return
    
    try:
        await update.message.reply_text("🔄 Assistant account ကို ခေါ်နေပါသည်...")
        
        # Initialize assistant client if not already connected
        if not bot_instance.assistant_client:
            client = TelegramClient(
                StringSession(bot_instance.assistant_session['session']),
                bot_instance.assistant_session['api_id'],
                bot_instance.assistant_session['api_hash']
            )
            await client.connect()
            bot_instance.assistant_client = client
        
        # Get assistant user info
        assistant_me = await bot_instance.assistant_client.get_me()
        assistant_user_id = assistant_me.id
        
        # Create invite link (bot must be admin with invite permissions)
        try:
            chat = await context.bot.get_chat(update.effective_chat.id)
            invite_link = await context.bot.create_chat_invite_link(
                chat_id=update.effective_chat.id,
                member_limit=1
            )
            
            # Assistant joins using the link
            from telethon.tl.functions.messages import ImportChatInviteRequest
            hash_part = invite_link.invite_link.split('/')[-1]
            await bot_instance.assistant_client(ImportChatInviteRequest(hash_part))
            
            # Wait a bit
            await asyncio.sleep(2)
            
            # Promote assistant to admin
            try:
                await context.bot.promote_chat_member(
                    chat_id=update.effective_chat.id,
                    user_id=assistant_user_id,
                    can_change_info=True,
                    can_delete_messages=True,
                    can_invite_users=True,
                    can_restrict_members=True,
                    can_pin_messages=True,
                    can_promote_members=False,
                    can_manage_chat=True,
                    can_manage_video_chats=True
                )
                
                await update.message.reply_text(
                    f"✅ **Assistant account ကို group မှာ add လုပ်ပြီး admin ပေးပြီးပါပြီ!**\n\n"
                    f"👤 Assistant: `{bot_instance.assistant_session['phone']}`\n"
                    f"🆔 User ID: `{assistant_user_id}`\n"
                    f"👑 Admin Rights: Granted\n\n"
                    f"🤖 Assistant က group ထဲမှာ command တွေကို သုံးနိုင်ပါပြီ။",
                    parse_mode='Markdown'
                )
            except TelegramError as e:
                await update.message.reply_text(
                    f"✅ Assistant account ကို group မှာ add လုပ်ပြီးပါပြီ!\n\n"
                    f"⚠️ Admin ပေးခြင်း မအောင်မြင်ပါ: {str(e)}\n\n"
                    f"💡 Manual ဖြင့် assistant ကို admin ပေးပါ:\n"
                    f"User ID: `{assistant_user_id}`",
                    parse_mode='Markdown'
                )
            
        except TelegramError as e:
            await update.message.reply_text(
                f"❌ Error: {str(e)}\n\n"
                f"💡 **Possible reasons:**\n"
                f"• Bot သည် group admin မဟုတ်ပါ\n"
                f"• Bot သည် invite link ဖန်တီးခွင့် မရှိပါ\n"
                f"• Bot သည် member များကို promote လုပ်ခွင့် မရှိပါ"
            )
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def update_bot_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Update bot file"""
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("⛔️ Owner ပဲ bot update လုပ်နိုင်ပါတယ်။")
        return
    
    bot_instance.waiting_for_bot_file[update.effective_user.id] = True
    await update.message.reply_text(
        "📤 Bot Python file ကို ပို့ပါ။\n"
        "⚠️ File format: .py"
    )

async def export_all_files(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Export all bot files as zip"""
    if not bot_instance.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔️ သင်သည် admin မဟုတ်ပါ။")
        return
    
    try:
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for filename in [FILTERS_FILE, ADMINS_FILE, DEVS_FILE, BOT_STATE_FILE, BOT_ACTIVE_GROUPS_FILE, MESSAGES_FILE, 
                           SPAM_STATE_FILE, HIDDEN_USERS_FILE, ASSISTANT_SESSION_FILE, DELETE_KEYWORDS_FILE, WELCOME_SETTINGS_FILE, AUTO_LEARN_FILE, CHAT_PATTERN_MEMORY_FILE, GROUP_MEMBERS_FILE, GROUP_ACTIVITY_FILE, GROUP_REPORT_SETTINGS_FILE, GLOBAL_BANS_FILE, GLOBAL_MUTES_FILE, DELETED_MESSAGES_FILE, FONT_SETTINGS_FILE]:
                if os.path.exists(filename):
                    zip_file.write(filename, os.path.basename(filename))
        
        zip_buffer.seek(0)
        
        await update.message.reply_document(
            document=zip_buffer,
            filename='bot_data.zip',
            caption="📦 **All Bot Data Files**\n\n✅ Download အောင်မြင်ပါပြီ။"
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle incoming messages"""
    if update.effective_chat and update.effective_user and is_group_chat(update):
        bot_instance.remember_group_member(update.effective_chat.id, update.effective_user)

    cache_message_for_recall(update)

    # Check per-group bot active state for FILTERS ONLY
    filter_active = True
    if is_group_chat(update):
        group_id = str(update.effective_chat.id)
        # If group is specifically disabled, skip filter processing
        if group_id in bot_instance.bot_active_groups and not bot_instance.bot_active_groups[group_id]:
            filter_active = False
    
    # Check if user is hidden and delete their messages (ALWAYS ACTIVE - not affected by stop_bot)
    if is_group_chat(update):
        group_id = update.effective_chat.id
        user_id = update.effective_user.id
        
        if group_id in bot_instance.hidden_users and user_id in bot_instance.hidden_users[group_id]:
            try:
                await update.message.delete()
                bot_instance.mark_message_deleted(group_id, update.message.message_id)
                logger.info(f"Deleted message from hidden user {user_id} in group {group_id}")
            except Exception as e:
                logger.error(f"Failed to delete message: {e}")
            return
    
    # Check delete keywords (ALWAYS ACTIVE - not affected by stop_bot)
    if is_group_chat(update) and bot_instance.delete_keywords:
        message_text = update.message.text
        if message_text:
            message_lower = message_text.lower()
            for keyword in bot_instance.delete_keywords:
                if keyword.lower() in message_lower:
                    try:
                        await update.message.delete()
                        bot_instance.mark_message_deleted(group_id, update.message.message_id)
                        logger.info(f"Deleted message containing keyword '{keyword}' in group {group_id}")
                    except Exception as e:
                        logger.error(f"Failed to delete message with keyword: {e}")
                    return
    
    # Handle assistant setup messages
    user_id = update.effective_user.id
    if user_id in bot_instance.waiting_for_assistant_setup:
        await handle_assistant_setup(update, context)
        return
    
    # Filter processing (affected by stop_bot)
    if not filter_active or not bot_instance.bot_active:
        return
    
    message_text = update.message.text
    if not message_text:
        return

    await learn_chat_reply_pattern(update)

    if update.effective_user and not update.effective_user.is_bot:
        current_user = update.effective_user
        bot_instance.learn_user_style_for_clone(
            current_user.id,
            getattr(current_user, 'username', None) or '',
            current_user.full_name or current_user.first_name or str(current_user.id),
            message_text
        )
        try:
            current_ts = asyncio.get_running_loop().time()
        except RuntimeError:
            current_ts = 0.0
        bot_instance.last_user_message_cache[f"{update.effective_chat.id}:{current_user.id}"] = {
            "text": message_text,
            "ts": current_ts
        }

    await auto_react_to_message(update, context, message_text)
    
    # Check filters
    message_lower = message_text.lower().strip()

    # Exact match
    for keyword, reply in bot_instance.filters.items():
        if message_lower == keyword.lower().strip():
            await send_filter_reply(update.message, reply)
            return

    # Word match
    message_words = message_lower.split()
    for keyword, reply in bot_instance.filters.items():
        keyword_lower = keyword.lower().strip()
        if keyword_lower in message_words:
            await send_filter_reply(update.message, reply)
            return

    await process_auto_learn_suggestion(update, context, message_text)

    thought_reply_text = bot_instance.pop_thought_reply(update.effective_chat.id, update.effective_user.id, message_text)
    if thought_reply_text:
        await update.message.reply_text(f"{random.choice(THOUGHT_REPLY_MIND_EMOJIS)} {thought_reply_text}")
        return

    if await reply_from_learned_chat_pattern(update, context, message_text):
        return

    if is_group_chat(update) and update.effective_chat and bot_instance.is_clone_chat_enabled(update.effective_chat.id):
        clone_user_id = bot_instance.get_clone_user_id_for_chat(update.effective_chat.id)
        if clone_user_id and not bot_instance.assistant_client and random.random() < CLONE_REPLY_PROBABILITY:
            clone_reply_text = bot_instance.generate_clone_reply(clone_user_id, message_text)
            if clone_reply_text:
                await update.message.reply_text(clone_reply_text)
                return

    await smart_auto_reply(update, context, message_text)

async def handle_assistant_setup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle assistant account setup process"""
    user_id = update.effective_user.id
    setup_data = bot_instance.waiting_for_assistant_setup[user_id]
    step = setup_data['step']
    
    try:
        if step == 'phone':
            phone = update.message.text.strip()
            
            # Validate phone format
            if not phone.startswith('+') or not phone[1:].replace(' ', '').isdigit():
                await update.message.reply_text(
                    "❌ Phone number format မှားနေပါသည်။\n"
                    "✅ Example: `+959123456789`",
                    parse_mode='Markdown'
                )
                return
            
            await update.message.reply_text(
                f"📱 Phone number: `{phone}`\n\n"
                f"🔑 API ID ကို ပို့ပါ။\n"
                f"💡 API ID/Hash ရယူရန်: https://my.telegram.org",
                parse_mode='Markdown'
            )
            
            setup_data['phone'] = phone
            setup_data['step'] = 'api_id'
        
        elif step == 'api_id':
            api_id = update.message.text.strip()
            
            if not api_id.isdigit():
                await update.message.reply_text("❌ API ID သည် number ဖြစ်ရပါမယ်။")
                return
            
            await update.message.reply_text(
                f"✅ API ID received\n\n"
                f"🔑 API Hash ကို ပို့ပါ။",
                parse_mode='Markdown'
            )
            
            setup_data['api_id'] = int(api_id)
            setup_data['step'] = 'api_hash'
        
        elif step == 'api_hash':
            api_hash = update.message.text.strip()
            
            await update.message.reply_text(
                "🔄 Connecting to Telegram...\n\n"
                "⏳ ခဏစောင့်ပါ..."
            )
            
            # Create Telethon client
            try:
                client = TelegramClient(
                    StringSession(),
                    setup_data['api_id'],
                    api_hash
                )
                await client.connect()
                
                # Send code
                await client.send_code_request(setup_data['phone'])
                
                await update.message.reply_text(
                    f"✅ Code ပို့ပြီးပါပြီ!\n\n"
                    f"📱 {setup_data['phone']} ကို code ပို့ပြီးပါပြီ။\n"
                    f"🔑 Code ကို ပို့ပါ။"
                )
                
                setup_data['api_hash'] = api_hash
                setup_data['client'] = client
                setup_data['step'] = 'code'
                
            except Exception as e:
                await update.message.reply_text(f"❌ Connection Error: {str(e)}")
                del bot_instance.waiting_for_assistant_setup[user_id]
        
        elif step == 'code':
            code = update.message.text.strip().replace(' ', '').replace('-', '')
            
            await update.message.reply_text("🔄 Verifying code...")
            
            try:
                client = setup_data['client']
                
                try:
                    await client.sign_in(setup_data['phone'], code)
                except SessionPasswordNeededError:
                    await update.message.reply_text(
                        "🔐 2FA Password လိုအပ်ပါသည်။\n\n"
                        "🔑 Password ကို ပို့ပါ။"
                    )
                    setup_data['step'] = '2fa'
                    return
                
                # Save session
                session_string = client.session.save()
                bot_instance.assistant_session = {
                    'phone': setup_data['phone'],
                    'api_id': setup_data['api_id'],
                    'api_hash': setup_data['api_hash'],
                    'session': session_string,
                    'connected': True
                }
                bot_instance.save_assistant_session()
                bot_instance.assistant_client = client
                
                await backup_to_channel(context)
                
                # Setup assistant message handlers
                await setup_assistant_handlers()
                
                await update.message.reply_text(
                    "✅ **Assistant Account ချိတ်ဆက်ပြီးပါပြီ!**\n\n"
                    f"📱 Phone: `{setup_data['phone']}`\n"
                    f"🤖 Status: Active\n\n"
                    f"📦 Session data backup လုပ်ပြီးပါပြီ။",
                    parse_mode='Markdown'
                )
                
                del bot_instance.waiting_for_assistant_setup[user_id]
                
            except Exception as e:
                await update.message.reply_text(f"❌ Error: {str(e)}")
                del bot_instance.waiting_for_assistant_setup[user_id]
        
        elif step == '2fa':
            password = update.message.text.strip()
            
            await update.message.reply_text("🔄 Verifying password...")
            
            try:
                client = setup_data['client']
                await client.sign_in(password=password)
                
                # Save session
                session_string = client.session.save()
                bot_instance.assistant_session = {
                    'phone': setup_data['phone'],
                    'api_id': setup_data['api_id'],
                    'api_hash': setup_data['api_hash'],
                    'session': session_string,
                    'connected': True
                }
                bot_instance.save_assistant_session()
                bot_instance.assistant_client = client
                
                await backup_to_channel(context)
                
                # Setup assistant message handlers
                await setup_assistant_handlers()
                
                await update.message.reply_text(
                    "✅ **Assistant Account ချိတ်ဆက်ပြီးပါပြီ!**\n\n"
                    f"📱 Phone: `{setup_data['phone']}`\n"
                    f"🤖 Status: Active\n"
                    f"🔐 2FA Enabled\n\n"
                    f"📦 Session data backup လုပ်ပြီးပါပြီ။",
                    parse_mode='Markdown'
                )
                
                del bot_instance.waiting_for_assistant_setup[user_id]
                
            except Exception as e:
                await update.message.reply_text(f"❌ Error: {str(e)}")
                del bot_instance.waiting_for_assistant_setup[user_id]
                
    except Exception as e:
        await update.message.reply_text(f"❌ Setup Error: {str(e)}")
        if user_id in bot_instance.waiting_for_assistant_setup:
            del bot_instance.waiting_for_assistant_setup[user_id]

async def setup_assistant_handlers():
    """Setup message handlers for assistant account with full command support"""
    if not bot_instance.assistant_client:
        return

    if bot_instance.assistant_handler_client_id == id(bot_instance.assistant_client):
        return
    
    @bot_instance.assistant_client.on(events.NewMessage)
    async def assistant_message_handler(event):
        """Handle messages and commands received by assistant"""
        try:
            if event.out:
                return

            message_text = (event.message.text or '').strip()
            sender = await event.get_sender()
            chat = await event.get_chat()

            if message_text and sender and not getattr(sender, 'bot', False):
                sender_name = getattr(sender, 'first_name', None) or getattr(sender, 'title', None) or getattr(sender, 'username', None) or str(sender.id)
                bot_instance.store_deleted_message_snapshot(
                    chat_id=event.chat_id,
                    user_id=sender.id,
                    user_name=sender_name,
                    message_id=event.message.id,
                    text=message_text,
                    username=getattr(sender, 'username', None),
                    chat_title=getattr(chat, 'title', None) or getattr(chat, 'first_name', None) or str(event.chat_id)
                )

            if not message_text:
                return

            if message_text.startswith('/'):
                parts = message_text.split()
                command = parts[0][1:].lower()

                if command == 'filters':
                    if bot_instance.filters:
                        response = "📋 **Filter များ:**\n\n"
                        for i, (keyword, reply) in enumerate(list(bot_instance.filters.items())[:10], 1):
                            reply_text = get_filter_preview(reply)
                            reply_text = reply_text if len(reply_text) <= 30 else reply_text[:27] + "..."
                            response += f"{i}. `{keyword}` ➜ `{reply_text}`\n"
                        response += f"\n📊 Total: {len(bot_instance.filters)} filters"
                        await event.reply(response)
                    else:
                        await event.reply("⚠️ Filter များမရှိသေးပါ။")
                    return

                if command == 'recall' and sender:
                    target_id = sender.id
                    target_name = getattr(sender, 'first_name', None) or getattr(sender, 'username', None) or str(sender.id)
                    if event.is_reply and bot_instance.is_admin(sender.id):
                        replied_msg = await event.get_reply_message()
                        reply_sender = await replied_msg.get_sender() if replied_msg else None
                        if reply_sender:
                            target_id = reply_sender.id
                            target_name = getattr(reply_sender, 'first_name', None) or getattr(reply_sender, 'username', None) or str(reply_sender.id)

                    recalled = bot_instance.get_latest_deleted_message(event.chat_id, target_id)
                    if not recalled:
                        await event.reply("⚠️ ပြန်ယူလို့ရမယ့် deleted message မတွေ့ပါ။")
                        return

                    rendered_box = format_recall_memory_box(recalled.get('user_name') or target_name, recalled.get('text') or '')
                    await event.reply(f"<pre>{html.escape(rendered_box)}</pre>", parse_mode='html')
                    return

                return

            message_lower = message_text.lower().strip()

            for keyword, reply in bot_instance.filters.items():
                if message_lower == keyword.lower().strip():
                    if await send_assistant_filter_reply(event, reply):
                        logger.info(f"Assistant replied with filter: {keyword}")
                    return

            message_words = message_lower.split()
            for keyword, reply in bot_instance.filters.items():
                keyword_lower = keyword.lower().strip()
                if keyword_lower in message_words:
                    if await send_assistant_filter_reply(event, reply):
                        logger.info(f"Assistant replied with filter: {keyword}")
                    return

            if sender and not getattr(sender, 'bot', False) and event.chat_id and bot_instance.is_clone_chat_enabled(event.chat_id):
                clone_user_id = bot_instance.get_clone_user_id_for_chat(event.chat_id)
                if clone_user_id and sender.id != clone_user_id and random.random() < CLONE_REPLY_PROBABILITY:
                    clone_reply_text = bot_instance.generate_clone_reply(clone_user_id, message_text)
                    if clone_reply_text:
                        await asyncio.sleep(random.uniform(0.8, 2.0))
                        await event.reply(clone_reply_text)
                        return

            if await assistant_handle_protect_reply(event, sender, message_text):
                return

            await assistant_handle_watch_reply(event, sender, message_text)

        except Exception as e:
            logger.error(f"Assistant handler error: {e}")

    @bot_instance.assistant_client.on(events.MessageDeleted)
    async def assistant_deleted_message_handler(event):
        """Track deleted messages detected by assistant account"""
        try:
            if event.chat_id is None:
                return
            for deleted_id in getattr(event, 'deleted_ids', []) or []:
                bot_instance.mark_message_deleted(event.chat_id, deleted_id)
        except Exception as e:
            logger.error(f"Assistant delete tracker error: {e}")

    @bot_instance.assistant_client.on(events.UserUpdate)
    async def assistant_typing_handler(event):
        """Predict replies when a user starts typing"""
        try:
            action = getattr(event, 'action', None)
            if not isinstance(action, types.SendMessageTypingAction):
                return

            chat_id = getattr(event, 'chat_id', None)
            user_id = getattr(event, 'user_id', None)
            if not chat_id or not user_id:
                return

            last_message_entry = bot_instance.last_user_message_cache.get(f"{chat_id}:{user_id}")
            if not isinstance(last_message_entry, dict):
                return

            trigger_text = (last_message_entry.get("text") or '').strip()
            if not is_valid_chat_pattern_trigger(trigger_text):
                return

            store = bot_instance.ensure_chat_pattern_store(chat_id)
            patterns = store.get("patterns", {})
            if not patterns:
                return

            trigger_key = normalize_chat_pattern_text(trigger_text)
            if not trigger_key:
                return

            candidate_entry = patterns.get(trigger_key)
            if not isinstance(candidate_entry, dict):
                similar_candidates = []
                for known_key, pattern_entry in patterns.items():
                    if not isinstance(pattern_entry, dict):
                        continue
                    similarity = compute_chat_pattern_similarity(trigger_key, known_key)
                    if similarity >= CHAT_PATTERN_SIMILARITY_THRESHOLD:
                        similar_candidates.append((similarity, pattern_entry))
                if similar_candidates:
                    similar_candidates.sort(key=lambda item: item[0], reverse=True)
                    candidate_entry = similar_candidates[0][1]

            if not isinstance(candidate_entry, dict):
                return

            predicted_reply = choose_learned_pattern_response(candidate_entry)
            if not predicted_reply:
                return

            bot_instance.set_thought_reply_cache(chat_id, user_id, trigger_text, predicted_reply)
        except Exception as e:
            logger.debug(f"Typing handler error: {e}")

    bot_instance.assistant_handler_client_id = id(bot_instance.assistant_client)
    logger.info("✅ Assistant message handlers setup completed with full command support")

def main():
    """Start the bot"""
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Register command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("cm", commands_list))
    application.add_handler(CommandHandler("admcm", admin_commands_list))
    application.add_handler(CommandHandler("id", get_user_id))
    application.add_handler(CommandHandler("recall", recall_message))
    application.add_handler(CommandHandler("info", info_command))
    application.add_handler(CommandHandler("report", report_command))
    application.add_handler(CommandHandler("reportmode", report_mode_command))
    application.add_handler(CommandHandler("reporttarget", report_target_command))
    application.add_handler(CommandHandler("setreportchannel", set_report_channel))
    application.add_handler(CommandHandler("reportstatus", report_status_command))
    application.add_handler(CommandHandler("dailyreport", daily_report_now))
    application.add_handler(CommandHandler("weeklyreport", weekly_report_now))
    application.add_handler(CommandHandler("sudolist", sudo_list))
    application.add_handler(CommandHandler(["tagall", "all"], tag_all_members))
    
    # Welcome/Bye management
    application.add_handler(CommandHandler("setwelcome", set_welcome))
    application.add_handler(CommandHandler("setbye", set_bye))
    application.add_handler(CommandHandler("delwelcome", del_welcome))
    application.add_handler(CommandHandler("delbye", del_bye))
    application.add_handler(CommandHandler("welcome", toggle_welcome))

    # Filter management
    application.add_handler(CommandHandler("filter", add_filter))
    application.add_handler(CommandHandler("delfilter", delete_filter))
    application.add_handler(CommandHandler("filters", list_filters))
    application.add_handler(CommandHandler("filter_data", export_filter_data))
    application.add_handler(CommandHandler("add_file", import_filter_file))
    
    # Delete keyword system
    application.add_handler(CommandHandler("add_delete_kw", add_delete_keyword))
    application.add_handler(CommandHandler("del_delete_kw", delete_delete_keyword))
    application.add_handler(CommandHandler("delete_kw_list", list_delete_keywords))
    application.add_handler(CommandHandler("clear_delete_kw", clear_delete_keywords))
    
    # Admin management
    application.add_handler(CommandHandler("admin", add_admin))
    application.add_handler(CommandHandler("rmadm", remove_admin))
    application.add_handler(CommandHandler("admins", list_admins))
    
    # Dev management
    application.add_handler(CommandHandler("dev", add_dev))
    application.add_handler(CommandHandler("rmdev", remove_dev))
    application.add_handler(CommandHandler("devs", list_devs))
    
    # Bot control
    application.add_handler(CommandHandler("stop_bot", stop_bot))
    application.add_handler(CommandHandler("start_bot", start_bot_command))
    application.add_handler(CommandHandler("file", export_all_files))
    
    # Database channel commands
    application.add_handler(CommandHandler("backup", backup_command))
    application.add_handler(CommandHandler("restore", restore_command))
    application.add_handler(CommandHandler("backup_status", backup_status_command))
    
    # Message management commands
    application.add_handler(CommandHandler("addmg", add_message))
    application.add_handler(CommandHandler("mgfile", export_messages))
    application.add_handler(CommandHandler("addmg_file", import_message_file))
    application.add_handler(CommandHandler("send", send_message_to_user))
    application.add_handler(CommandHandler("sendgp", send_to_group))
    application.add_handler(CommandHandler("gplist", list_groups))
    application.add_handler(CommandHandler(["sendall", "broadcast"], send_to_all_groups))
    application.add_handler(CommandHandler("gban", gban_user_command))
    application.add_handler(CommandHandler("ungban", ungban_user_command))
    application.add_handler(CommandHandler("gmute", gmute_user_command))
    application.add_handler(CommandHandler("ungmute", ungmute_user_command))
    application.add_handler(CommandHandler("spm", spam_user))
    application.add_handler(CommandHandler("stopspm", stop_spam))
    application.add_handler(CommandHandler("update_bot", update_bot_file))
    
    # Hide user commands
    application.add_handler(CommandHandler("hide", hide_user))
    application.add_handler(CommandHandler("unhide", unhide_user))
    application.add_handler(CommandHandler("hidelist", list_hidden_users))
    
    # Assistant commands
    application.add_handler(CommandHandler("add_ast", add_assistant))
    application.add_handler(CommandHandler("disconnect_ast", disconnect_assistant))
    application.add_handler(CommandHandler("ast_status", assistant_status))
    application.add_handler(CommandHandler("join", join_group_with_assistant))
    application.add_handler(CommandHandler("join_bot", join_bot_command))
    application.add_handler(CommandHandler("join_ast", join_ast_command))
    application.add_handler(CommandHandler("cloneuser", clone_user_command))
    application.add_handler(CommandHandler("clonechat", clone_chat_command))
    application.add_handler(CommandHandler("ass", assistant_control_command))
    application.add_handler(CommandHandler("asspanel", assistant_panel_command))
    application.add_handler(CommandHandler("font", font_command))
    
    # Callback handlers
    application.add_handler(CallbackQueryHandler(handle_moderation_callback, pattern=r'^mod:'))
    application.add_handler(CallbackQueryHandler(handle_assistant_panel_callback, pattern=r'^assp:'))
    application.add_handler(CallbackQueryHandler(handle_font_callback, pattern=r'^font:'))

    # Message handlers
    application.add_handler(MessageHandler(filters.ALL, enforce_global_restrictions), group=-2)
    application.add_handler(MessageHandler(filters.ALL, track_group_activity_event), group=-1)
    application.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, handle_new_chat_members))
    application.add_handler(MessageHandler(filters.StatusUpdate.LEFT_CHAT_MEMBER, handle_left_chat_member))
    application.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Start auto backup task
    loop = asyncio.get_event_loop()
    loop.create_task(auto_backup_task(application.bot))
    loop.create_task(group_activity_flush_task())
    
    # Restore data on startup
    loop.create_task(restore_from_channel(application.bot))
    loop.create_task(scheduled_group_report_loop(application.bot))
    
    # Initialize assistant if session exists
    async def init_assistant():
        if bot_instance.assistant_session and bot_instance.assistant_session.get('connected'):
            try:
                client = TelegramClient(
                    StringSession(bot_instance.assistant_session['session']),
                    bot_instance.assistant_session['api_id'],
                    bot_instance.assistant_session['api_hash']
                )
                await client.connect()
                bot_instance.assistant_client = client
                await setup_assistant_handlers()
                await client.run_until_disconnected()
                logger.info("✅ Assistant account initialized and running")
            except Exception as e:
                logger.error(f"❌ Failed to initialize assistant: {e}")
    
    loop.create_task(init_assistant())
    
    logger.info("🤖 Bot started successfully!")
    logger.info(f"📦 Database Channel: {DATABASE_CHANNEL}")
    logger.info("🔄 Auto backup: Every 6 hours")
    logger.info("✨ New Features: Delete Keywords, Join Bot/AST commands, Daily/Weekly Group Reports")
    
    # Start polling
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
