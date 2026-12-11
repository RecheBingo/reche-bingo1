import time
import requests
import telebot
from telebot.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    WebAppInfo,
)

# ====== የReche Bingo መቼቶች ======
BOT_TOKEN = "9024782426:AAH_-2atxvUXsaxjFd7D1SVPZQZThzy3LUI".strip().replace(" ", "")
WEBAPP_URL = "https://rechebingo.github.io/RecheBingo/".strip()
DB_URL = "https://reche-bingo1-default-rtdb.firebaseio.com"
ADMIN_ID = 7253155766

TELEBIRR_PHONE = "0931449126"
TELEBIRR_NAME = "Demeke Neguse"
CBE_ACCOUNT = "1000244697791"
CBE_NAME = "Demeke Neguse"
GROUP_LINK = "https://t.me/RecheBingoBot"
ADMIN_USERNAME = "@RecheBingoBot"
# ==================================

bot = telebot.TeleBot(BOT_TOKEN)
user_states = {}  # {tg_id: {"mode": "deposit" | "withdraw"}}


def get_user_data(tg_id: int, full_name: str) -> dict:
    try:
        r = requests.get(f"{DB_URL}/users/{tg_id}.json", timeout=8)
        data = r.json()
        if isinstance(data, dict):
            bal = data.get("balance", 0)
            bal = int(round(bal)) if isinstance(bal, (int, float)) else 0
            return {"name": data.get("name") or full_name, "balance": max(0, bal)}
        default_user = {"name": full_name, "balance": 0}
        requests.patch(f"{DB_URL}/users/{tg_id}.json", json=default_user, timeout=8)
        return default_user
    except Exception as e:
        print("DB user get error:", e)
        return {"name": full_name, "balance": 0}


def get_user_balance(tg_id: int, full_name: str) -> int:
    return get_user_data(tg_id, full_name)["balance"]


def set_user_balance(tg_id: int, new_balance: int) -> bool:
    try:
        r = requests.patch(
            f"{DB_URL}/users/{tg_id}.json",
            json={"balance": max(0, int(round(new_balance)))},
            timeout=8,
        )
        return r.status_code == 200
    except Exception as e:
        print("DB balance update error:", e)
        return False


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn_play = KeyboardButton("🎲 Play Reche Bingo", web_app=WebAppInfo(url=WEBAPP_URL))
    btn_deposit = KeyboardButton("💳 Deposit 💰")
    btn_withdraw = KeyboardButton("💸 Withdraw 💰")
    btn_balance = KeyboardButton("💰 Balance")
    btn_rules = KeyboardButton("📜 How to Play")
    btn_group = KeyboardButton("👥 Join Group")
    btn_contact = KeyboardButton("📞 Contact Us")

    kb.add(btn_play)
    kb.add(btn_deposit, btn_withdraw)
    kb.add(btn_balance, btn_rules)
    kb.add(btn_group, btn_contact)
    return kb


def cancel_keyboard() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(KeyboardButton("❌ ሰርዝ (Cancel)"))
    return kb


def parse_amount_and_details(text: str):
    """ከተጻፈው ጽሁፍ የብር መጠን ለማውጣት ይሞክራል (ካልተገኘ None ይመልሳል)"""
    import re
    matches = re.findall(r"(?<!\d)(\d+(?:\.\d+)?)(?!\d)", text.replace(",", ""))
    if not matches:
        return None
    # ብዙ ቁጥሮች ካሉ በተለምዶ የብር መጠን ገደብ ውስጥ ያለውን ወይም የመጀመሪያውን እንይዛለን
    for m in matches:
        val = float(m)
        if 1 <= val <= 1000000:
            return int(round(val)) if val.is_integer() else val
    return None


@bot.message_handler(commands=["start"])
def handle_start(message):
    print("GOT START:", message.chat.id)
    u = message.from_user
    user_states.pop(u.id, None)
    full_name = " ".join([x for x in [u.first_name, u.last_name] if x]) or (u.username or "ተጫዋች")
    bal = get_user_balance(u.id, full_name)

    text = (
        f"🎲 *Welcome to Reche Bingo, {full_name}!*\n"
        f"💰 *Balance:* `{bal} ብር`\n\n"
        "ካርቴላ ይምረጡ፣ የሚጠሩትን ቁጥሮች ይከታተሉ እና *BINGO* በማለት ያሸንፉ!\n"
        "ለመጫወት ከታች ያለውን *🎲 Play Reche Bingo* ይጫኑ።"
    )
    bot.send_message(message.chat.id, text, parse_mode="Markdown", reply_markup=main_menu_keyboard())


@bot.message_handler(func=lambda m: m.text == "❌ ሰርዝ (Cancel)")
def handle_cancel(message):
    user_states.pop(message.from_user.id, None)
    bot.send_message(message.chat.id, "ተሰርዟል። ወደ ዋናው ሜኑ ተመልሰዋል።", reply_markup=main_menu_keyboard())


@bot.message_handler(func=lambda m: m.text == "💰 Balance")
def handle_balance(message):
    u = message.from_user
    full_name = " ".join([x for x in [u.first_name, u.last_name] if x]) or (u.username or "ተጫዋች")
    bal = get_user_balance(u.id, full_name)
    bot.send_message(
        message.chat.id,
        f"💰 *የእርስዎ ቀሪ ሂሳብ (Balance):* `{bal} ብር`\n"
        f"🆔 *ID:* `{u.id}`",
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )


@bot.message_handler(func=lambda m: m.text == "💳 Deposit 💰")
def handle_deposit(message):
    u = message.from_user
    user_states[u.id] = {"mode": "deposit"}
    text = (
        "💳 *ገቢ ማድረጊያ (Deposit)*\n\n"
        f"📱 *Telebirr:* `{TELEBIRR_PHONE}` ({TELEBIRR_NAME})\n"
        f"🏦 *CBE Birr:* `{CBE_ACCOUNT}` ({CBE_NAME})\n\n"
        "1️⃣ ከላይ ባለው አካውንት ብር ይላኩ\n"
        "2️⃣ የላኩትን *የብር መጠን* እና *የደረሰኝ ኮድ / SMS* በአንድ መልዕክት እዚህ ይላኩ\n"
        "   (ለምሳሌ፦ `100 ብር - FT26345XXXXX`)\n"
        "3️⃣ አድሚኑ ሲያጸድቅ ሂሳብዎ ወዲያውኑ ይጨምራል"
    )
    bot.send_message(message.chat.id, text, parse_mode="Markdown", reply_markup=cancel_keyboard())


@bot.message_handler(func=lambda m: m.text == "💸 Withdraw 💰")
def handle_withdraw(message):
    u = message.from_user
    full_name = " ".join([x for x in [u.first_name, u.last_name] if x]) or (u.username or "ተጫዋች")
    bal = get_user_balance(u.id, full_name)
    user_states[u.id] = {"mode": "withdraw"}
    text = (
        "💸 *ወጪ ማውጫ (Withdraw)*\n\n"
        f"💰 *የአሁኑ ቀሪ ሂሳብዎ:* `{bal} ብር`\n\n"
        "የሚያወጡትን *የብር መጠን* እና *የመቀበያ ስልክ / CBE አካውንት* በአንድ መልዕክት ይላኩ\n"
        "(ለምሳሌ፦ `50 ብር - Telebirr 09XXXXXXXX`)"
    )
    bot.send_message(message.chat.id, text, parse_mode="Markdown", reply_markup=cancel_keyboard())


@bot.message_handler(func=lambda m: m.text == "📜 How to Play")
def handle_how_to_play(message):
    text = (
        "📜 *የReche Bingo ጨዋታ ህግጋት*\n\n"
        "• 1 ካርቴላ = 10 ብር\n"
        "• በአንድ ዙር እስከ 3 ካርቴላ መምረጥ ይችላሉ\n"
        "• የተጠሩትን ቁጥሮች በ5×5 ሰሌዳዎ ላይ ምልክት ያድርጉ\n"
        "• አግድም፣ ቋሚ ወይም ሰያፍ መስመር ሲያሟሉ *🏆 BINGO!* ይጫኑ"
    )
    bot.send_message(message.chat.id, text, parse_mode="Markdown", reply_markup=main_menu_keyboard())


@bot.message_handler(func=lambda m: m.text == "👥 Join Group")
def handle_group(message):
    bot.send_message(
        message.chat.id,
        f"👥 *የReche Bingo ግሩፕ:*\n{GROUP_LINK}",
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )


@bot.message_handler(func=lambda m: m.text == "📞 Contact Us")
def handle_contact(message):
    bot.send_message(
        message.chat.id,
        f"📞 *ድጋፍ እና አድሚን:*\n{ADMIN_USERNAME}\n"
        f"Telebirr: `{TELEBIRR_PHONE}` | CBE: `{CBE_ACCOUNT}`",
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )


@bot.message_handler(func=lambda m: m.from_user.id in user_states)
def handle_tx_input(message):
    u = message.from_user
    state = user_states.get(u.id)
    if not state:
        return

    mode = state.get("mode")
    raw_text = (message.text or "").strip()
    full_name = " ".join([x for x in [u.first_name, u.last_name] if x]) or (u.username or "ተጫዋች")
    username_str = f"@{u.username}" if u.username else "የለውም"
    bal = get_user_balance(u.id, full_name)
    amount = parse_amount_and_details(raw_text)

    if amount is None or amount <= 0:
        bot.send_message(
            message.chat.id,
            "⚠️ እባክዎ ትክክለኛ የብር መጠን ያካትቱ (ለምሳሌ፦ `100 ብር - FT123456`) ወይም *❌ ሰርዝ (Cancel)* ይጫኑ።",
            parse_mode="Markdown",
            reply_markup=cancel_keyboard(),
        )
        return

    if mode == "deposit":
        tx_id = f"dep_{u.id}_{int(time.time())}"
        tx_data = {
            "txId": tx_id,
            "type": "deposit",
            "userId": u.id,
            "userName": full_name,
            "username": u.username or "",
            "amount": amount,
            "details": raw_text,
            "status": "pending",
            "createdAt": int(time.time() * 1000),
        }
        try:
            requests.put(f"{DB_URL}/deposits/{tx_id}.json", json=tx_data, timeout=8)
        except Exception as e:
            print("Deposit DB error:", e)

        user_states.pop(u.id, None)
        bot.send_message(
            message.chat.id,
            f"✅ *የገቢ ጥያቄዎ ተልኳል!*\n"
            f"💵 *መጠን:* `{amount} ብር`\n"
            "አድሚኑ ሲያረጋግጥ ሂሳብዎ ወዲያውኑ ይጨምራል።",
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard(),
        )

        admin_kb = InlineKeyboardMarkup()
        admin_kb.add(
            InlineKeyboardButton("✅ አጽድቅ (Approve)", callback_data=f"dep_ok:{tx_id}"),
            InlineKeyboardButton("❌ ውድቅ አድርግ", callback_data=f"dep_no:{tx_id}"),
        )
        admin_msg = (
            "📥 *አዲስ የገቢ (Deposit) ጥያቄ!*\n\n"
            f"👤 *ተጫዋች:* {full_name} ({username_str})\n"
            f"🆔 *User ID:* `{u.id}`\n"
            f"💰 *የአሁን ባላንስ:* `{bal} ብር`\n"
            f"💵 *የገቢ መጠን:* `{amount} ብር`\n"
            f"📝 *ዝርዝር/ደረሰኝ:* `{raw_text}`"
        )
        try:
            bot.send_message(ADMIN_ID, admin_msg, parse_mode="Markdown", reply_markup=admin_kb)
        except Exception as e:
            print("Admin notify deposit error:", e)

    elif mode == "withdraw":
        if amount > bal:
            bot.send_message(
                message.chat.id,
                f"⚠️ ቀሪ ሂሳብዎ `{bal} ብር` ብቻ ነው። ከቀሪ ሂሳብዎ በላይ (`{amount} ብር`) ማውጣት አይችሉም።\n"
                "እባክዎ ትክክለኛ የብር መጠን ያስገቡ ወይም *❌ ሰርዝ (Cancel)* ይጫኑ።",
                parse_mode="Markdown",
                reply_markup=cancel_keyboard(),
            )
            return

        tx_id = f"wdr_{u.id}_{int(time.time())}"
        tx_data = {
            "txId": tx_id,
            "type": "withdraw",
            "userId": u.id,
            "userName": full_name,
            "username": u.username or "",
            "amount": amount,
            "details": raw_text,
            "status": "pending",
            "createdAt": int(time.time() * 1000),
        }
        try:
            requests.put(f"{DB_URL}/withdrawals/{tx_id}.json", json=tx_data, timeout=8)
        except Exception as e:
            print("Withdraw DB error:", e)

        user_states.pop(u.id, None)
        bot.send_message(
            message.chat.id,
            f"📤 *የወጪ ጥያቄዎ ተልኳል!*\n"
            f"💵 *መጠን:* `{amount} ብር`\n"
            "አድሚኑ ሲያጸድቅ ክፍያው ይላክልዎታል።",
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard(),
        )

        admin_kb = InlineKeyboardMarkup()
        admin_kb.add(
            InlineKeyboardButton("✅ ወጪ አጽድቅ", callback_data=f"wdr_ok:{tx_id}"),
            InlineKeyboardButton("❌ ውድቅ አድርግ", callback_data=f"wdr_no:{tx_id}"),
        )
        admin_msg = (
            "📤 *አዲስ የወጪ (Withdraw) ጥያቄ!*\n\n"
            f"👤 *ተጫዋች:* {full_name} ({username_str})\n"
            f"🆔 *User ID:* `{u.id}`\n"
            f"💰 *የአሁን ባላንስ:* `{bal} ብር`\n"
            f"💵 *የወጪ መጠን:* `{amount} ብር`\n"
            f"📝 *መቀበያ/ዝርዝር:* `{raw_text}`"
        )
        try:
            bot.send_message(ADMIN_ID, admin_msg, parse_mode="Markdown", reply_markup=admin_kb)
        except Exception as e:
            print("Admin notify withdraw error:", e)


@bot.callback_query_handler(func=lambda call: True)
def handle_admin_callback(call):
    if call.from_user.id != ADMIN_ID:
        bot.answer_callback_query(call.id, "ይህ ትዕዛዝ ለአድሚን ብቻ ነው።", show_alert=True)
        return

    data = call.data or ""
    if ":" not in data:
        return

    action, tx_id = data.split(":", 1)

    if action.startswith("dep_"):
        try:
            r = requests.get(f"{DB_URL}/deposits/{tx_id}.json", timeout=8)
            tx = r.json()
        except Exception as e:
            print("Fetch deposit error:", e)
            bot.answer_callback_query(call.id, "ዳታቤዝ ስህተት አጋጥሟል።", show_alert=True)
            return

        if not isinstance(tx, dict):
            bot.answer_callback_query(call.id, "ጥያቄው አልተገኘም።", show_alert=True)
            return

        if tx.get("status") != "pending":
            bot.answer_callback_query(call.id, f"ይህ ጥያቄ ቀድሞ ({tx.get('status')}) ተወስኖበታል።", show_alert=True)
            return

        uid = int(tx["userId"])
        amt = int(round(float(tx["amount"])))

        if action == "dep_ok":
            curr_bal = get_user_balance(uid, tx.get("userName") or "ተጫዋች")
            new_bal = curr_bal + amt
            set_user_balance(uid, new_bal)
            requests.patch(f"{DB_URL}/deposits/{tx_id}.json", json={"status": "approved"}, timeout=8)
            bot.answer_callback_query(call.id, f"✅ {amt} ብር ጸድቋል!")
            bot.edit_message_text(
                f"{call.message.text}\n\n✅ *ጸድቋል (Approved)* — አዲስ ባላንስ: `{new_bal} ብር`",
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                parse_mode="Markdown",
            )
            try:
                bot.send_message(
                    uid,
                    f"✅ *የገቢ ጥያቄዎ ጸድቋል!*\n"
                    f"💵 የተጨመረ ብር: `+{amt} ብር`\n"
                    f"💰 የአሁኑ ቀሪ ሂሳብዎ: `{new_bal} ብር`",
                    parse_mode="Markdown",
                )
            except Exception as e:
                print("Notify user deposit ok error:", e)

        elif action == "dep_no":
            requests.patch(f"{DB_URL}/deposits/{tx_id}.json", json={"status": "rejected"}, timeout=8)
            bot.answer_callback_query(call.id, "❌ ውድቅ ተደርጓል።")
            bot.edit_message_text(
                f"{call.message.text}\n\n❌ *ውድቅ ተደርጓል (Rejected)*",
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                parse_mode="Markdown",
            )
            try:
                bot.send_message(
                    uid,
                    f"❌ *የገቢ ጥያቄዎ ተቀባይነት አላገኘም (Rejected)*\n"
                    f"💵 መጠን: `{amt} ብር`\n"
                    "ለተጨማሪ መረጃ አድሚኑን ያነጋግሩ።",
                    parse_mode="Markdown",
                )
            except Exception as e:
                print("Notify user deposit no error:", e)

    elif action.startswith("wdr_"):
        try:
            r = requests.get(f"{DB_URL}/withdrawals/{tx_id}.json", timeout=8)
            tx = r.json()
        except Exception as e:
            print("Fetch withdrawal error:", e)
            bot.answer_callback_query(call.id, "ዳታቤዝ ስህተት አጋጥሟል።", show_alert=True)
            return

        if not isinstance(tx, dict):
            bot.answer_callback_query(call.id, "ጥያቄው አልተገኘም።", show_alert=True)
            return

        if tx.get("status") != "pending":
            bot.answer_callback_query(call.id, f"ይህ ጥያቄ ቀድሞ ({tx.get('status')}) ተወስኖበታል።", show_alert=True)
            return

        uid = int(tx["userId"])
        amt = int(round(float(tx["amount"])))

        if action == "wdr_ok":
            curr_bal = get_user_balance(uid, tx.get("userName") or "ተጫዋች")
            if amt > curr_bal:
                bot.answer_callback_query(call.id, f"⚠️ የተጫዋቹ ባላንስ ({curr_bal} ብር) በቂ አይደለም!", show_alert=True)
                return
            new_bal = curr_bal - amt
            set_user_balance(uid, new_bal)
            requests.patch(f"{DB_URL}/withdrawals/{tx_id}.json", json={"status": "approved"}, timeout=8)
            bot.answer_callback_query(call.id, f"✅ {amt} ብር ወጪ ጸድቋል!")
            bot.edit_message_text(
                f"{call.message.text}\n\n✅ *ወጪ ጸድቋል (Approved)* — አዲስ ባላንስ: `{new_bal} ብር`",
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                parse_mode="Markdown",
            )
            try:
                bot.send_message(
                    uid,
                    f"✅ *የወጪ ጥያቄዎ ጸድቋል!*\n"
                    f"💵 የተከፈለ ብር: `-{amt} ብር`\n"
                    f"💰 የቀረ ሂሳብዎ: `{new_bal} ብር`",
                    parse_mode="Markdown",
                )
            except Exception as e:
                print("Notify user withdraw ok error:", e)

        elif action == "wdr_no":
            requests.patch(f"{DB_URL}/withdrawals/{tx_id}.json", json={"status": "rejected"}, timeout=8)
            bot.answer_callback_query(call.id, "❌ ወጪው ውድቅ ተደርጓል።")
            bot.edit_message_text(
                f"{call.message.text}\n\n❌ *ውድቅ ተደርጓል (Rejected)*",
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                parse_mode="Markdown",
            )
            try:
                bot.send_message(
                    uid,
                    f"❌ *የወጪ ጥያቄዎ ውድቅ ተደርጓል (Rejected)*\n"
                    f"💵 መጠን: `{amt} ብር`\n"
                    "ቀሪ ሂሳብዎ አልተቀነሰም። ለተጨማሪ መረጃ አድሚኑን ያነጋግሩ።",
                    parse_mode="Markdown",
                )
            except Exception as e:
                print("Notify user withdraw no error:", e)


if __name__ == "__main__":
    bot.remove_webhook()
    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
        except Exception as e:
            print("Polling error, retrying in 3s:", e)
            time.sleep(3)
