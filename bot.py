import os
import requests
import telebot
from telebot import types

BOT_TOKEN = os.getenv("BOT_TOKEN", "_9024782426:AAFS-tPDN0DsZ-qrxHHjFWpRegU3X9LI62c")
ADMIN_ID = int(os.getenv("ADMIN_ID", "7253155766"))  # የእርስዎን Telegram Numeric ID ያስገቡ

FIREBASE_DB_URL = os.getenv(
    "FIREBASE_DB_URL", "<div id="dep-info-box" style="font-size:12px;color:#374151;background:#f9fafb;padding:10px;border-radius:10px;border:1px solid #e5e7eb;margin-bottom:10px;line-height:1.6;">
  <div>👤 <strong>ስም:</strong> Demeke Neguse Mebera</div>
  <div>📱 <strong>Telebirr:</strong> <code>0931449126</code></div>
  <div>🏦 <strong>CBE Birr:</strong> <code>0924559663</code></div>
  <div style="font-size:11px;color:#6b7280;margin-top:4px;">
    ገንዘቡን ካስገቡ በኋላ ከታች መጠኑን እና የደረሰኝ ቁጥሩን (Transaction ID) ያስገቡ።
  </div>
</div>
"
).rstrip("/")
GAME_URL = os.getenv(
    "GAME_URL", "https://rechebingo.github.io/reche-bingo1/"
)

ACCOUNT_HOLDER = "Demeke Neguse Mebera"
TELEBIRR_NUMBER = "0931449126"
CBE_BIRR_NUMBER = "0924559663"
REFERRAL_BONUS = 10.0

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

# የተጠቃሚ ውይይት ሁኔታ (deposit / withdraw) እና ቋንቋ (am / en)
user_states = {}
user_langs = {}


def fb_get(path: str):
    r = requests.get(f"{FIREBASE_DB_URL}/{path.lstrip('/')}.json", timeout=15)
    r.raise_for_status()
    return r.json()


def fb_put(path: str, data):
    r = requests.put(
        f"{FIREBASE_DB_URL}/{path.lstrip('/')}.json", json=data, timeout=15
    )
    r.raise_for_status()
    return r.json()


def fb_post(path: str, data):
    r = requests.post(
        f"{FIREBASE_DB_URL}/{path.lstrip('/')}.json", json=data, timeout=15
    )
    r.raise_for_status()
    return r.json()


def get_lang(uid: int) -> str:
    if uid in user_langs:
        return user_langs[uid]
    try:
        lang = fb_get(f"users/{uid}/lang")
        if lang in ("am", "en"):
            user_langs[uid] = lang
            return lang
    except Exception:
        pass
    return "am"


def set_lang(uid: int, lang: str):
    user_langs[uid] = lang
    try:
        fb_put(f"users/{uid}/lang", lang)
    except Exception:
        pass


def get_balance(uid: int) -> float:
    val = fb_get(f"users/{uid}/balance")
    try:
        return round(float(val or 0), 2)
    except (TypeError, ValueError):
        return 0.0


def set_balance(uid: int, amount: float) -> float:
    rounded = round(float(amount), 2)
    fb_put(f"users/{uid}/balance", rounded)
    return rounded


def add_transaction(uid: int, category: str, tx_type: str, amount: float, note: str, status: str):
    tx_data = {
        "category": category,
        "type": tx_type,
        "amount": round(float(amount), 2),
        "note": note,
        "status": status,
    }
    return fb_post(f"transactions/{uid}", tx_data)


def ensure_user(message, referrer_id: int | None = None):
    uid = message.from_user.id
    existing = fb_get(f"users/{uid}")
    if not isinstance(existing, dict):
        user_obj = {
            "id": uid,
            "name": message.from_user.first_name or "Player",
            "username": message.from_user.username or "",
            "balance": 0.0,
            "lang": get_lang(uid),
            "referral_bonus_given": False,
        }
        if referrer_id and referrer_id != uid:
            user_obj["invited_by"] = referrer_id
        fb_put(f"users/{uid}", user_obj)
        if referrer_id and referrer_id != uid:
            fb_put(f"referrals/{referrer_id}/{uid}", True)
    else:
        if referrer_id and referrer_id != uid and not existing.get("invited_by"):
            fb_put(f"users/{uid}/invited_by", referrer_id)
            fb_put(f"referrals/{referrer_id}/{uid}", True)


def main_menu_keyboard(lang: str) -> types.ReplyKeyboardMarkup:
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    if lang == "en":
        kb.row("🎮 Play Reche Bingo", "💰 Balance")
        kb.row("➕ Deposit", "➖ Withdraw")
        kb.row("🎁 Invite", "🌐 Language")
    else:
        kb.row("🎮 ቢንጎ ተጫወት", "💰 ቀሪ ሂሳብ")
        kb.row("➕ ገቢ አስገባ", "➖ ወጪ አውጣ")
        kb.row("🎁 ጋብዝ", "🌐 ቋንቋ")
    return kb


def play_inline_keyboard(lang: str) -> types.InlineKeyboardMarkup:
    ikb = types.InlineKeyboardMarkup()
    label = "🚀 Open Reche Bingo" if lang == "en" else "🚀 Reche Bingo ክፈት"
    ikb.add(types.InlineKeyboardButton(text=label, web_app=types.WebAppInfo(url=GAME_URL)))
    return ikb


@bot.message_handler(commands=["start"])
def cmd_start(message):
    uid = message.from_user.id
    parts = message.text.split()
    ref_id = None
    if len(parts) > 1 and parts[1].startswith("ref_"):
        try:
            ref_id = int(parts[1].replace("ref_", "").strip())
        except ValueError:
            ref_id = None

    try:
        ensure_user(message, ref_id)
    except Exception as e:
        bot.send_message(uid, f"Database error: {e}")
        return

    lang = get_lang(uid)
    if lang == "en":
        msg = (
            f"Welcome to <b>Reche Bingo</b>!\n\n"
            f"Account: <b>{ACCOUNT_HOLDER}</b>\n"
            f"Telebirr: <code>{TELEBIRR_NUMBER}</code>\n"
            f"CBE Birr: <code>{CBE_BIRR_NUMBER}</code>"
        )
    else:
        msg = (
            f"እንኳን ወደ <b>Reche Bingo</b> በደህና መጡ!\n\n"
            f"የሂሳብ ስም: <b>{ACCOUNT_HOLDER}</b>\n"
            f"Telebirr: <code>{TELEBIRR_NUMBER}</code>\n"
            f"CBE Birr: <code>{CBE_BIRR_NUMBER}</code>"
        )
    bot.send_message(uid, msg, reply_markup=main_menu_keyboard(lang))
    bot.send_message(
        uid,
        "👇" if lang == "en" else "ጨዋታውን ለመክፈት ከታች ይጫኑ:",
        reply_markup=play_inline_keyboard(lang),
    )


@bot.message_handler(commands=["play"])
@bot.message_handler(func=lambda m: m.text in ["🎮 ቢንጎ ተጫወት", "🎮 Play Reche Bingo"])
def cmd_play(message):
    uid = message.from_user.id
    lang = get_lang(uid)
    txt = "Open Reche Bingo Mini App:" if lang == "en" else "የ Reche Bingo ጨዋታን ይክፈቱ:"
    bot.send_message(uid, txt, reply_markup=play_inline_keyboard(lang))


@bot.message_handler(commands=["balance"])
@bot.message_handler(func=lambda m: m.text in ["💰 ቀሪ ሂሳብ", "💰 Balance"])
def cmd_balance(message):
    uid = message.from_user.id
    lang = get_lang(uid)
    try:
        bal = get_balance(uid)
        if lang == "en":
            bot.send_message(uid, f"💰 Your current balance: <b>{bal:.2f} ETB</b>")
        else:
            bot.send_message(uid, f"💰 የአሁኑ ቀሪ ሂሳብዎ: <b>{bal:.2f} ብር</b>")
    except Exception as e:
        bot.send_message(uid, f"Error: {e}")


@bot.message_handler(commands=["lang"])
@bot.message_handler(func=lambda m: m.text in ["🌐 ቋንቋ", "🌐 Language"])
def cmd_lang(message):
    uid = message.from_user.id
    ikb = types.InlineKeyboardMarkup()
    ikb.row(
        types.InlineKeyboardButton("🇪🇹 አማርኛ", callback_data="set_lang_am"),
        types.InlineKeyboardButton("🇬🇧 English", callback_data="set_lang_en"),
    )
    bot.send_message(uid, "ቋንቋ ይምረጡ / Choose language:", reply_markup=ikb)


@bot.callback_query_handler(func=lambda c: c.data in ["set_lang_am", "set_lang_en"])
def cb_set_lang(call):
    uid = call.from_user.id
    lang = "en" if call.data == "set_lang_en" else "am"
    set_lang(uid, lang)
    bot.answer_callback_query(call.id, "Saved")
    done_txt = "Language set to English." if lang == "en" else "ቋንቋ ወደ አማርኛ ተቀይሯል።"
    bot.send_message(uid, done_txt, reply_markup=main_menu_keyboard(lang))


@bot.message_handler(commands=["invite"])
@bot.message_handler(func=lambda m: m.text in ["🎁 ጋብዝ", "🎁 Invite"])
def cmd_invite(message):
    uid = message.from_user.id
    lang = get_lang(uid)
    bot_user = bot.get_me().username
    ref_link = f"https://t.me/{bot_user}?start=ref_{uid}"
    refs = fb_get(f"referrals/{uid}")
    count = len(refs) if isinstance(refs, dict) else 0

    if lang == "en":
        txt = (
            f"🎁 <b>Invite Friends</b>\n"
            f"Invited users: <b>{count}</b>\n"
            f"Bonus per approved deposit: <b>{REFERRAL_BONUS:.2f} ETB</b>\n\n"
            f"Your link:\n<code>{ref_link}</code>"
        )
    else:
        txt = (
            f"🎁 <b>ጓደኞችን ይጋብዙ</b>\n"
            f"የተጋበዙ ሰዎች ብዛት: <b>{count}</b>\n"
            f"የተጋባዥ ገቢ ሲጸድቅ የሚገኝ ቦነስ: <b>{REFERRAL_BONUS:.2f} ብር</b>\n\n"
            f"የግብዣ ሊንክዎ:\n<code>{ref_link}</code>"
        )
    bot.send_message(uid, txt)


@bot.message_handler(commands=["deposit"])
@bot.message_handler(func=lambda m: m.text in ["➕ ገቢ አስገባ", "➕ Deposit"])
def cmd_deposit(message):
    uid = message.from_user.id
    lang = get_lang(uid)
    user_states[uid] = {"step": "awaiting_deposit_info"}

    if lang == "en":
        txt = (
            f"➕ <b>Deposit Instructions</b>\n"
            f"Name: <b>{ACCOUNT_HOLDER}</b>\n"
            f"Telebirr: <code>{TELEBIRR_NUMBER}</code>\n"
            f"CBE Birr: <code>{CBE_BIRR_NUMBER}</code>\n\n"
            f"Send amount and transaction reference in one message, e.g.:\n"
            f"<code>100 TX12345678</code>"
        )
    else:
        txt = (
            f"➕ <b>የገቢ ማስገቢያ መመሪያ</b>\n"
            f"የሂሳብ ስም: <b>{ACCOUNT_HOLDER}</b>\n"
            f"Telebirr: <code>{TELEBIRR_NUMBER}</code>\n"
            f"CBE Birr: <code>{CBE_BIRR_NUMBER}</code>\n\n"
            f"ገንዘቡን ካስገቡ በኋላ መጠኑን እና የደረሰኝ ቁጥር በአንድ መልዕክት ይላኩ (ለምሳሌ: <code>100 TX12345678</code>):"
        )
    bot.send_message(uid, txt)


@bot.message_handler(commands=["withdraw"])
@bot.message_handler(func=lambda m: m.text in ["➖ ወጪ አውጣ", "➖ Withdraw"])
def cmd_withdraw(message):
    uid = message.from_user.id
    lang = get_lang(uid)
    user_states[uid] = {"step": "awaiting_withdraw_info"}

    if lang == "en":
        txt = (
            f"➖ <b>Withdraw Request</b>\n"
            f"Send amount and receiving account (Telebirr/CBE), e.g.:\n"
            f"<code>100 Telebirr 0911223344</code>"
        )
    else:
        txt = (
            f"➖ <b>የወጪ ጥያቄ</b>\n"
            f"የሚወጣውን ብር መጠን እና የሚላክበትን ስልክ/ባንክ በአንድ መልዕክት ይላኩ (ለምሳሌ: <code>100 Telebirr 0911223344</code>):"
        )
    bot.send_message(uid, txt)


@bot.message_handler(func=lambda m: m.from_user.id in user_states)
def handle_state_input(message):
    uid = message.from_user.id
    lang = get_lang(uid)
    state = user_states.get(uid, {})
    step = state.get("step")
    text = (message.text or "").strip()

    if step == "awaiting_deposit_info":
        parts = text.split(maxsplit=1)
        try:
            amt = round(float(parts[0]), 2)
            if amt <= 0:
                raise ValueError
        except (IndexError, ValueError):
            bot.send_message(uid, "እባክዎ ትክክለኛ መጠን እና ደረሰኝ ያስገቡ (ለምሳሌ: 100 TX12345)።")
            return

        ref = parts[1].strip() if len(parts) > 1 else "NoRef"
        tx_res = add_transaction(uid, "deposit", "Deposit", amt, ref, "pending")
        tx_key = (tx_res or {}).get("name", "")
        user_states.pop(uid, None)

        bot.send_message(
            uid,
            f"⏳ የ <b>{amt:.2f} ብር</b> የገቢ ጥያቄ ተልኳል (Ref: <code>{ref}</code>)። በአስተዳዳሪ ሲጸድቅ ሂሳብዎ ይጨምራል።",
        )

        if ADMIN_ID:
            ikb = types.InlineKeyboardMarkup()
            ikb.row(
                types.InlineKeyboardButton("✅ አጽድቅ", callback_data=f"dep_app_{uid}_{amt}_{tx_key}"),
                types.InlineKeyboardButton("❌ ውድቅ አድርግ", callback_data=f"dep_rej_{uid}_{amt}_{tx_key}"),
            )
            bot.send_message(
                ADMIN_ID,
                f"📥 <b>አዲስ የገቢ ጥያቄ</b>\n"
                f"User ID: <code>{uid}</code>\n"
                f"Amount: <b>{amt:.2f} ብር</b>\n"
                f"Ref: <code>{ref}</code>",
                reply_markup=ikb,
            )

    elif step == "awaiting_withdraw_info":
        parts = text.split(maxsplit=1)
        try:
            amt = round(float(parts[0]), 2)
            if amt <= 0:
                raise ValueError
        except (IndexError, ValueError):
            bot.send_message(uid, "እባክዎ ትክክለኛ መጠን እና አድራሻ ያስገቡ (ለምሳሌ: 100 Telebirr 0911223344)።")
            return

        dest = parts[1].strip() if len(parts) > 1 else "Unspecified"
        cur_bal = get_balance(uid)
        if amt > cur_bal:
            user_states.pop(uid, None)
            bot.send_message(uid, f"❌ በቂ ቀሪ ሂሳብ የለዎትም (ቀሪ ሂሳብ: <b>{cur_bal:.2f} ብር</b>)።")
            return

        new_bal = set_balance(uid, cur_bal - amt)
        tx_res = add_transaction(uid, "withdraw", "Withdraw", -amt, dest, "pending")
        tx_key = (tx_res or {}).get("name", "")
        user_states.pop(uid, None)

        bot.send_message(
            uid,
            f"✅ የ <b>{amt:.2f} ብር</b> የወጪ ጥያቄ ተመዝግቧል። ቀሪ ሂሳብ: <b>{new_bal:.2f} ብር</b>።",
        )

        if ADMIN_ID:
            ikb = types.InlineKeyboardMarkup()
            ikb.row(
                types.InlineKeyboardButton("✅ አጽድቅ", callback_data=f"wd_app_{uid}_{amt}_{tx_key}"),
                types.InlineKeyboardButton("❌ ውድቅ አድርግ", callback_data=f"wd_rej_{uid}_{amt}_{tx_key}"),
            )
            bot.send_message(
                ADMIN_ID,
                f"📤 <b>አዲስ የወጪ ጥያቄ</b>\n"
                f"User ID: <code>{uid}</code>\n"
                f"Amount: <b>{amt:.2f} ብር</b>\n"
                f"To: <code>{dest}</code>",
                reply_markup=ikb,
            )


@bot.callback_query_handler(func=lambda c: c.data.startswith(("dep_app_", "dep_rej_", "wd_app_", "wd_rej_")))
def handle_admin_callbacks(call):
    if ADMIN_ID and call.from_user.id != ADMIN_ID:
        bot.answer_callback_query(call.id, "Admin only", show_alert=True)
        return

    parts = call.data.split("_", 4)
    action_grp = f"{parts[0]}_{parts[1]}"
    target_uid = int(parts[2])
    amt = round(float(parts[3]), 2)
    tx_key = parts[4] if len(parts) > 4 else ""

    if action_grp == "dep_app":
        cur_bal = get_balance(target_uid)
        set_balance(target_uid, cur_bal + amt)
        if tx_key:
            fb_put(f"transactions/{target_uid}/{tx_key}/status", "approved")

        # Referral bonus check on first approved deposit
        u_data = fb_get(f"users/{target_uid}") or {}
        inviter = u_data.get("invited_by")
        if inviter and not u_data.get("referral_bonus_given"):
            try:
                inv_uid = int(inviter)
                inv_bal = get_balance(inv_uid)
                set_balance(inv_uid, inv_bal + REFERRAL_BONUS)
                add_transaction(
                    inv_uid, "referral", "Referral Bonus", REFERRAL_BONUS, f"From {target_uid}", "approved"
                )
                fb_put(f"users/{target_uid}/referral_bonus_given", True)
                bot.send_message(inv_uid, f"🎁 የጋበዙት ተጠቃሚ ገቢ በማጽደቁ <b>{REFERRAL_BONUS:.2f} ብር</b> ቦነስ ተጨምሮልዎታል!")
            except Exception:
                pass

        bot.edit_message_text(
            f"{call.message.text}\n\n✅ <b>Approved</b>",
            call.message.chat.id,
            call.message.message_id,
        )
        bot.send_message(target_uid, f"✅ የ <b>{amt:.2f} ብር</b> ገቢዎ ጸድቋል!")

    elif action_grp == "dep_rej":
        if tx_key:
            fb_put(f"transactions/{target_uid}/{tx_key}/status", "rejected")
        bot.edit_message_text(
            f"{call.message.text}\n\n❌ <b>Rejected</b>",
            call.message.chat.id,
            call.message.message_id,
        )
        bot.send_message(target_uid, f"❌ የ <b>{amt:.2f} ብር</b> የገቢ ጥያቄ ውድቅ ተደርጓል።")

    elif action_grp == "wd_app":
        if tx_key:
            fb_put(f"transactions/{target_uid}/{tx_key}/status", "approved")
        bot.edit_message_text(
            f"{call.message.text}\n\n✅ <b>Approved</b>",
            call.message.chat.id,
            call.message.message_id,
        )
        bot.send_message(target_uid, f"✅ የ <b>{amt:.2f} ብር</b> የወጪ ጥያቄዎ ጸድቋል።")

    elif action_grp == "wd_rej":
        cur_bal = get_balance(target_uid)
        set_balance(target_uid, cur_bal + amt)
        if tx_key:
            fb_put(f"transactions/{target_uid}/{tx_key}/status", "rejected")
        bot.edit_message_text(
            f"{call.message.text}\n\n❌ <b>Rejected & Refunded</b>",
            call.message.chat.id,
            call.message.message_id,
        )
        bot.send_message(target_uid, f"❌ የ <b>{amt:.2f} ብር</b> ወጪ ውድቅ በመደረጉ ብሩ ወደ ሂሳብዎ ተመልሷል።")

    bot.answer_callback_query(call.id, "Done")


@bot.message_handler(commands=["addbal"])
def cmd_addbal(message):
    if ADMIN_ID and message.from_user.id != ADMIN_ID:
        return
    parts = message.text.split()
    if len(parts) < 3:
        bot.send_message(message.chat.id, "አጠቃቀም: /addbal <user_id> <amount>")
        return
    target_uid = int(parts[1])
    amt = round(float(parts[2]), 2)
    new_bal = set_balance(target_uid, get_balance(target_uid) + amt)
    add_transaction(target_uid, "admin", "Admin Credit", amt, "Manual addbal", "approved")
    bot.send_message(message.chat.id, f"✅ ለ <code>{target_uid}</code> +{amt:.2f} ብር ተጨምሯል። አዲስ ሂሳብ: <b>{new_bal:.2f} ብር</b>")
    bot.send_message(target_uid, f"💰 <b>{amt:.2f} ብር</b> ወደ ሂሳብዎ ገብቷል። አዲስ ቀሪ ሂሳብ: <b>{new_bal:.2f} ብር</b>")


if __name__ == "__main__":
    print("Reche Bingo bot is running...")
    bot.infinity_polling(skip_pending=True)
