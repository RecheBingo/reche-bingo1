import os
import time
import requests
import telebot
from telebot import types

# ================= ማስተካከያዎች (Config) =================
BOT_TOKEN = os.getenv("BOT_TOKEN", "9024782426:AAHH92RgDhZJrW5aSWgsCgW_d81ut_oGUNA")
FIREBASE_DB_URL = os.getenv(
    "FIREBASE_DB_URL", "const FIREBASE_DB_URL = "https://reche-bingo1-default-rtdb.firebaseio.com";
")
GAME_URL = "https://rechebingo.github.io/reche-bingo1/"
ADMIN_ID = int(os.getenv("ADMIN_ID", "7253155766"))  # የእርስዎ Telegram User ID

TELEBIRR_NUMBER = "0931449126 (demeke neguse)"
CBE_BIRR_NUMBER = "0924559663 (demeke neguse)"

bot = telebot.TeleBot(9024782426:AAFS-tPDN0DsZ-qrxHHjFWpRegU3X9LI62c)

# ================= የቋንቋ ጽሑፎች (AM / EN) =================
TEXTS = {
    "am": {
        "welcome": (
            "እንኳን ወደ *Reche Bingo* በደህና መጡ! 🎉\n\nከታች ካሉት ቁልፎች ወይም ከ *Menu* ትዕዛዞች"
            " ይምረጡ፦"
        ),
        "choose_lang": (
            "እባክዎ የሚፈልጉትን ቋንቋ ይምረጡ / Please choose your language:"
        ),
        "lang_updated": "✅ ቋንቋ ወደ *አማርኛ* ተቀይሯል።",
        "play_btn": "🎮 መጫወት ጀምር",
        "balance_btn": "💰 ሂሳቤን አሳይ",
        "deposit_btn": "➕ ገንዘብ አስገባ",
        "withdraw_btn": "➖ ገንዘብ አውጣ",
        "play_msg": "🎮 *Reche Bingo* ለመጫወት ከታች ያለውን ቁልፍ ይጫኑ፦",
        "open_game": "🚀 ጨዋታውን ክፈት (Play Now)",
        "balance_msg": "💰 የአሁኑ ቀሪ ሂሳብዎ፡ *{balance:.2f} ብር*",
        "deposit_msg": (
            "➕ *ገንዘብ ለማስገባት (Deposit)*\n\n"
            f"📱 *Telebirr:* `{0931449126}`\n"
            f"🏦 *CBE Birr:* `{0924559663}`\n\n"
            "ገንዘቡን ካስገቡ በኋላ የደረሰኝ ቁጥሩን (Transaction ID) ወይም የSMS መልዕክቱን እዚህ ይላኩ።"
        ),
        "deposit_received": (demeke neguse mebera
            "⏳ የገቢ ማረጋገጫዎ ለአስተዳዳሪ ተልኳል። እንደተረጋገጠ ሂሳብዎ ላይ ይገባል።"
        ),
        "withdraw_ask_amount": "➖ ማውጣት የሚፈልጉትን የብር መጠን ያስገቡ (ለምሳሌ፡ 100)፦",
        "withdraw_ask_phone": "📱 ገንዘቡ የሚላክበትን ስልክ ቁጥር እና ባንክ ይጻፉ (ለምሳሌ፡ Telebirr 0911...)፦",
        "withdraw_low_bal": "❌ በቂ ቀሪ ሂሳብ የለዎትም። ቀሪ ሂሳብዎ፡ *{balance:.2f} ብር*",
        "withdraw_sent": "✅ የ *{amount:.2f} ብር* የማውጣት ጥያቄዎ ለአስተዳዳሪ ተልኳል።",
        "transfer_format": (
            "💸 *ገንዘብ ለመላክ (Transfer)*\n\n"
            "በዚህ ቅርጸት ይላኩ፡ `/transfer የተቀባይ_ID መጠን`\n"
            "ለምሳሌ፡ `/transfer 987654321 50`"
        ),
        "transfer_success": "✅ *{amount:.2f} ብር* ወደ ተጠቃሚ `{to_id}` በተሳካ ሁኔታ ተልኳል።",
        "transfer_received": "🎉 ከተጠቃሚ `{from_id}` *{amount:.2f} ብር* ደርሶዎታል!",
        "invalid_input": "❌ የተሳሳተ አጻጻፍ ነው። እባክዎ በትክክል ይሞክሩ።",
        "no_tx": "📄 እስካሁን ምንም የሂሳብ እንቅስቃሴ የለም።",
        "tx_header": "📄 *የቅርብ ጊዜ እንቅስቃሴዎችዎ (Transactions)፦*\n\n",
        "invite_msg": (
            "🎁 *ጓደኛዎን ይጋብዙ (Invite)*\n\n"
            "ይህንን ሊንክ ለጓደኞችዎ ያጋሩ፦\n`{link}`"
        ),
        "support_msg": "📞 *እርዳታ ከፈለጉ (Support)*\n\nአስተዳዳሪውን እዚህ ያግኙ፡ @RecheBingoSupport",
    },
    "en": {
        "welcome": (
            "Welcome to *Reche Bingo*! 🎉\n\nChoose an option below or use the"
            " *Menu* commands:"
        ),
        "choose_lang": (
            "Please choose your language / እባክዎ የሚፈልጉትን ቋንቋ ይምረጡ:"
        ),
        "lang_updated": "✅ Language changed to *English*.",
        "play_btn": "🎮 Start playing",
        "balance_btn": "💰 Show my balance",
        "deposit_btn": "➕ Deposit money",
        "withdraw_btn": "➖ Withdraw money",
        "play_msg": "🎮 Tap the button below to launch *Reche Bingo*:",
        "open_game": "🚀 Open Game (Play Now)",
        "balance_msg": "💰 Your current balance: *{balance:.2f} ETB*",
        "deposit_msg": (
            "➕ *Deposit Money*\n\n"
            f"📱 *Telebirr:* `{TELEBIRR_NUMBER}`\n"
            f"🏦 *CBE Birr:* `{CBE_BIRR_NUMBER}`\n\n"
            "After sending, paste your Transaction ID or SMS confirmation here."
        ),
        "deposit_received": (
            "⏳ Your deposit proof has been sent to admin for approval."
        ),
        "withdraw_ask_amount": "➖ Enter the amount to withdraw (e.g., 100):",
        "withdraw_ask_phone": "📱 Enter your phone number & method (e.g., Telebirr 0911...):",
        "withdraw_low_bal": "❌ Insufficient balance. Current balance: *{balance:.2f} ETB*",
        "withdraw_sent": "✅ Your withdrawal request of *{amount:.2f} ETB* has been sent.",
        "transfer_format": (
            "💸 *Send Money (Transfer)*\n\n"
            "Use format: `/transfer RECEIVER_ID AMOUNT`\n"
            "Example: `/transfer 987654321 50`"
        ),
        "transfer_success": "✅ Sent *{amount:.2f} ETB* to user `{to_id}`.",
        "transfer_received": "🎉 You received *{amount:.2f} ETB* from user `{from_id}`!",
        "invalid_input": "❌ Invalid format or amount. Please try again.",
        "no_tx": "📄 No transactions found yet.",
        "tx_header": "📄 *Recent Transactions:*\n\n",
        "invite_msg": (
            "🎁 *Bring Your Friend (Invite)*\n\n"
            "Share your referral link:\n`{link}`"
        ),
        "support_msg": "📞 *Contact Us (Support)*\n\nReach our support team: @RecheBingoSupport",
    },
}

# ================= Firebase ረዳት ፈንክሽኖች =================
def fb_get(path: str):
    try:
        r = requests.get(f"{FIREBASE_DB_URL}/{path}.json", timeout=5)
        return r.json() if r.ok else None
    except Exception as e:
        print("FB GET error:", e)
        return None


def fb_put(path: str, data):
    try:
        requests.put(f"{FIREBASE_DB_URL}/{path}.json", json=data, timeout=5)
    except Exception as e:
        print("FB PUT error:", e)


def fb_post(path: str, data):
    try:
        requests.post(f"{FIREBASE_DB_URL}/{path}.json", json=data, timeout=5)
    except Exception as e:
        print("FB POST error:", e)


def ensure_user(user):
    uid = str(user.id)
    data = fb_get(f"users/{uid}")
    if not data:
        data = {
            "name": user.first_name or "Player",
            "username": user.username or "",
            "balance": 0.0,
            "lang": "am",
            "created_at": int(time.time()),
        }
        fb_put(f"users/{uid}", data)
    return data


def get_lang(user_id: int) -> str:
    lang = fb_get(f"users/{user_id}/lang")
    return lang if lang in ("am", "en") else "am"


def get_balance(user_id: int) -> float:
    bal = fb_get(f"users/{user_id}/balance")
    return float(bal) if bal is not None else 0.0


def update_balance(user_id: int, delta: float, tx_type: str, note: str = "") -> float:
    current = get_balance(user_id)
    new_bal = round(current + delta, 2)
    fb_put(f"users/{user_id}/balance", new_bal)
    fb_post(
        f"transactions/{user_id}",
        {
            "type": tx_type,
            "amount": delta,
            "note": note,
            "time": time.strftime("%Y-%m-%d %H:%M"),
        },
    )
    return new_bal


def main_keyboard(lang: str) -> types.ReplyKeyboardMarkup:
    t = TEXTS[lang]
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(
        types.KeyboardButton(t["play_btn"]),
        types.KeyboardButton(t["balance_btn"]),
        types.KeyboardButton(t["deposit_btn"]),
        types.KeyboardButton(t["withdraw_btn"]),
    )
    return kb


# ================= 1. /start =================
@bot.message_handler(commands=["start"])
def cmd_start(message):
    user_data = ensure_user(message.from_user)
    lang = user_data.get("lang", "am")

    # የግብዣ ሊንክ (Referral) ካለ
    parts = message.text.split()
    if len(parts) > 1 and parts[1].isdigit():
        ref_id = parts[1]
        if ref_id != str(message.from_user.id) and not user_data.get("referred_by"):
            fb_put(f"users/{message.from_user.id}/referred_by", ref_id)

    bot.send_message(
        message.chat.id,
        TEXTS[lang]["welcome"],
        parse_mode="Markdown",
        reply_markup=main_keyboard(lang),
    )


# ================= 2. /language =================
@bot.message_handler(commands=["language"])
def cmd_language(message):
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("🇪🇹 አማርኛ", callback_data="lang_am"),
        types.InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
    )
    bot.send_message(message.chat.id, TEXTS["am"]["choose_lang"], reply_markup=kb)


@bot.callback_query_handler(func=lambda c: c.data.startswith("lang_"))
def on_lang_select(call):
    new_lang = "am" if call.data == "lang_am" else "en"
    fb_put(f"users/{call.from_user.id}/lang", new_lang)
    t = TEXTS[new_lang]
    bot.answer_callback_query(call.id, t["lang_updated"])
    bot.edit_message_text(
        t["lang_updated"],
        call.message.chat.id,
        call.message.message_id,
        parse_mode="Markdown",
    )
    bot.send_message(
        call.message.chat.id,
        t["welcome"],
        parse_mode="Markdown",
        reply_markup=main_keyboard(new_lang),
    )


# ================= 3. /play =================
@bot.message_handler(commands=["play"])
@bot.message_handler(func=lambda m: m.text in [TEXTS["am"]["play_btn"], TEXTS["en"]["play_btn"]])
def cmd_play(message):
    lang = get_lang(message.from_user.id)
    t = TEXTS[lang]
    kb = types.InlineKeyboardMarkup()
    # Telegram WebApp / Mini App ቁልፍ
    kb.add(types.InlineKeyboardButton(t["open_game"], web_app=types.WebAppInfo(url=GAME_URL)))
    bot.send_message(message.chat.id, t["play_msg"], parse_mode="Markdown", reply_markup=kb)


# ================= 4. /balance =================
@bot.message_handler(commands=["balance"])
@bot.message_handler(func=lambda m: m.text in [TEXTS["am"]["balance_btn"], TEXTS["en"]["balance_btn"]])
def cmd_balance(message):
    lang = get_lang(message.from_user.id)
    bal = get_balance(message.from_user.id)
    bot.send_message(
        message.chat.id,
        TEXTS[lang]["balance_msg"].format(balance=bal),
        parse_mode="Markdown",
    )


# ================= 5. /deposit =================
@bot.message_handler(commands=["deposit"])
@bot.message_handler(func=lambda m: m.text in [TEXTS["am"]["deposit_btn"], TEXTS["en"]["deposit_btn"]])
def cmd_deposit(message):
    lang = get_lang(message.from_user.id)
    msg = bot.send_message(message.chat.id, TEXTS[lang]["deposit_msg"], parse_mode="Markdown")
    bot.register_next_step_handler(msg, process_deposit_proof)


def process_deposit_proof(message):
    if message.text and message.text.startswith("/"):
        return
    uid = message.from_user.id
    lang = get_lang(uid)
    proof = message.text or "[Photo/Media]"

    # ለአስተዳዳሪ (Admin) ማሳወቂያ መላክ
    admin_text = (
        f"📥 *አዲስ የገቢ ጥያቄ (Deposit)*\n"
        f"👤 ተጠቃሚ፡ `{uid}` ({message.from_user.first_name})\n"
        f"📝 መረጃ፡ `{proof}`\n\n"
        f"ለማጽደቅ፡ `/addbal {uid} 100`"
    )
    bot.send_message(ADMIN_ID, admin_text, parse_mode="Markdown")
    bot.send_message(message.chat.id, TEXTS[lang]["deposit_received"])


# የአስተዳዳሪ ሂሳብ መጨመሪያ ትዕዛዝ: /addbal USER_ID AMOUNT
@bot.message_handler(commands=["addbal"])
def admin_add_balance(message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = message.text.split()
    if len(parts) != 3:
        bot.reply_to(message, "Usage: `/addbal USER_ID AMOUNT`", parse_mode="Markdown")
        return
    try:
        target_id = int(parts[1])
        amount = float(parts[2])
        new_bal = update_balance(target_id, amount, "Deposit", "Admin approved")
        bot.reply_to(message, f"✅ `{target_id}` ላይ {amount} ብር ተጨምሯል። አዲስ ሂሳብ፡ {new_bal}", parse_mode="Markdown")
        bot.send_message(target_id, f"✅ *{amount:.2f} ብር* ሂሳብዎ ላይ ተጨምሯል! አዲስ ቀሪ ሂሳብ፡ *{new_bal:.2f} ብር*", parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(message, f"Error: {e}")


# ================= 6. /withdraw =================
@bot.message_handler(commands=["withdraw"])
@bot.message_handler(func=lambda m: m.text in [TEXTS["am"]["withdraw_btn"], TEXTS["en"]["withdraw_btn"]])
def cmd_withdraw(message):
    lang = get_lang(message.from_user.id)
    msg = bot.send_message(message.chat.id, TEXTS[lang]["withdraw_ask_amount"])
    bot.register_next_step_handler(msg, process_withdraw_amount)


def process_withdraw_amount(message):
    uid = message.from_user.id
    lang = get_lang(uid)
    t = TEXTS[lang]
    try:
        amount = float(message.text.strip())
        if amount <= 0:
            raise ValueError
    except Exception:
        bot.send_message(message.chat.id, t["invalid_input"])
        return

    bal = get_balance(uid)
    if amount > bal:
        bot.send_message(message.chat.id, t["withdraw_low_bal"].format(balance=bal), parse_mode="Markdown")
        return

    msg = bot.send_message(message.chat.id, t["withdraw_ask_phone"])
    bot.register_next_step_handler(msg, process_withdraw_details, amount)


def process_withdraw_details(message, amount: float):
    uid = message.from_user.id
    lang = get_lang(uid)
    t = TEXTS[lang]
    details = message.text.strip()

    # ሂሳቡን አስቀድሞ መቀነስ
    update_balance(uid, -amount, "Withdraw", details)

    admin_text = (
        f"📤 *አዲስ የወጪ ጥያቄ (Withdraw)*\n"
        f"👤 ተጠቃሚ፡ `{uid}` ({message.from_user.first_name})\n"
        f"💰 መጠን፡ *{amount:.2f} ብር*\n"
        f"📱 አድራሻ፡ `{details}`"
    )
    bot.send_message(ADMIN_ID, admin_text, parse_mode="Markdown")
    bot.send_message(message.chat.id, t["withdraw_sent"].format(amount=amount), parse_mode="Markdown")


# ================= 7. /transfer =================
@bot.message_handler(commands=["transfer"])
def cmd_transfer(message):
    uid = message.from_user.id
    lang = get_lang(uid)
    t = TEXTS[lang]
    parts = message.text.split()

    if len(parts) != 3:
        bot.send_message(message.chat.id, t["transfer_format"], parse_mode="Markdown")
        return

    try:
        to_id = int(parts[1])
        amount = float(parts[2])
        if amount <= 0 or to_id == uid:
            raise ValueError
    except Exception:
        bot.send_message(message.chat.id, t["invalid_input"])
        return

    bal = get_balance(uid)
    if amount > bal:
        bot.send_message(message.chat.id, t["withdraw_low_bal"].format(balance=bal), parse_mode="Markdown")
        return

    if not fb_get(f"users/{to_id}"):
        bot.send_message(message.chat.id, t["invalid_input"])
        return

    update_balance(uid, -amount, "Transfer Out", f"To {to_id}")
    update_balance(to_id, amount, "Transfer In", f"From {uid}")

    bot.send_message(message.chat.id, t["transfer_success"].format(amount=amount, to_id=to_id), parse_mode="Markdown")
    try:
        to_lang = get_lang(to_id)
        bot.send_message(to_id, TEXTS[to_lang]["transfer_received"].format(amount=amount, from_id=uid), parse_mode="Markdown")
    except Exception:
        pass


# ================= 8. /transactions =================
@bot.message_handler(commands=["transactions"])
def cmd_transactions(message):
    uid = message.from_user.id
    lang = get_lang(uid)
    t = TEXTS[lang]
    txs = fb_get(f"transactions/{uid}")

    if not txs:
        bot.send_message(message.chat.id, t["no_tx"])
        return

    # የመጨረሻዎቹን 10 እንቅስቃሴዎች ማሳየት
    items = list(txs.values())[-10:]
    lines = [t["tx_header"]]
    for item in reversed(items):
        sign = "+" if item["amount"] >= 0 else ""
        lines.append(f"• *{item['type']}*: `{sign}{item['amount']:.2f} ETB` ({item.get('time', '')})")

    bot.send_message(message.chat.id, "\n".join(lines), parse_mode="Markdown")


# ================= 9. /invite =================
@bot.message_handler(commands=["invite"])
def cmd_invite(message):
    uid = message.from_user.id
    lang = get_lang(uid)
    bot_username = bot.get_me().username
    link = f"https://t.me/{bot_username}?start={uid}"
    bot.send_message(
        message.chat.id,
        TEXTS[lang]["invite_msg"].format(link=link),
        parse_mode="Markdown",
    )


# ================= 10. /support =================
@bot.message_handler(commands=["support"])
def cmd_support(message):
    lang = get_lang(message.from_user.id)
    bot.send_message(message.chat.id, TEXTS[lang]["support_msg"], parse_mode="Markdown")


if __name__ == "__main__":
    print("Reche Bingo Bot is running...")
    bot.infinity_polling(skip_pending=True)
