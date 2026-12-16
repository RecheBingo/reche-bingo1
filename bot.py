import time
import threading
import requests
import telebot
from telebot import types

BOT_TOKEN = "9024782426:AAFS-tPDN0DsZ-qrxHHjFWpRegU3X9LI62c"
ADMIN_CHAT_ID = 7253155766  # የአንተን የቴሌግራም numeric chat ID እዚህ አስገባ
FIREBASE_DB_URL = "https://reche-bingo1-default-rtdb.firebaseio.com"

bot = telebot.TeleBot(9024782426:AAFS-tPDN0DsZ-qrxHHjFWpRegU3X9LI62c)

notified_deposits = set()
notified_withdrawals = set()
initialized_existing = False


def fb_get(path):
    url = f"{FIREBASE_DB_URL}/{path}.json"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    return resp.json()


def fb_patch(path, data):
    url = f"{FIREBASE_DB_URL}/{path}.json"
    resp = requests.patch(url, json=data, timeout=10)
    resp.raise_for_status()
    return resp.json()


def fb_add_balance(user_id, delta_amount):
    curr_val = fb_get(f"users/{user_id}/balance")
    curr_bal = float(curr_val or 0)
    new_bal = round(curr_bal + float(delta_amount), 2)
    url = f"{FIREBASE_DB_URL}/users/{user_id}/balance.json"
    resp = requests.put(url, json=new_bal, timeout=10)
    resp.raise_for_status()
    return new_bal


def send_deposit_notification(dep_id, item):
    user_id = item.get("userId", "unknown")
    username = item.get("username", "")
    user_label = f"@{username}" if username else f"ID: {user_id}"
    amount = item.get("amount", 0)
    method = item.get("method", "N/A")
    ref = item.get("reference", "N/A")

    text = (
        "📥 *አዲስ የገቢ (Deposit) ጥያቄ!*\n\n"
        f"👤 ተጫዋች: `{user_label}` (`{user_id}`)\n"
        f"💰 መጠን: *{amount} Birr*\n"
        f"🏦 መንገድ: *{method}*\n"
        f"🧾 Reference: `{ref}`\n"
        f"🆔 Request ID: `{dep_id}`"
    )

    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("✅ Approve (+Balance)", callback_data=f"dep_app:{dep_id}"),
        types.InlineKeyboardButton("❌ Reject", callback_data=f"dep_rej:{dep_id}")
    )

    bot.send_message(ADMIN_CHAT_ID, text, parse_mode="Markdown", reply_markup=markup)


def send_withdraw_notification(wd_id, item):
    user_id = item.get("userId", "unknown")
    username = item.get("username", "")
    user_label = f"@{username}" if username else f"ID: {user_id}"
    amount = item.get("amount", 0)
    method = item.get("method", "N/A")
    account = item.get("account", "N/A")

    text = (
        "📤 *አዲስ የወጪ (Withdraw) ጥያቄ!*\n\n"
        f"👤 ተጫዋች: `{user_label}` (`{user_id}`)\n"
        f"💸 መጠን: *{amount} Birr*\n"
        f"🏦 መንገድ: *{method}*\n"
        f"📱 አካውንት/ስልክ: `{account}`\n"
        f"🆔 Request ID: `{wd_id}`"
    )

    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("✅ Mark Paid", callback_data=f"wd_app:{wd_id}"),
        types.InlineKeyboardButton("↩️ Reject & Refund", callback_data=f"wd_rej:{wd_id}")
    )

    bot.send_message(ADMIN_CHAT_ID, text, parse_mode="Markdown", reply_markup=markup)


def poll_firebase_transactions():
    global initialized_existing

    while True:
        try:
            deposits = fb_get("deposits") or {}
            withdrawals = fb_get("withdrawals") or {}

            if not initialized_existing:
                for k in deposits.keys():
                    notified_deposits.add(k)
                for k in withdrawals.keys():
                    notified_withdrawals.add(k)
                initialized_existing = True
            else:
                for dep_id, item in deposits.items():
                    if dep_id not in notified_deposits and isinstance(item, dict):
                        notified_deposits.add(dep_id)
                        if item.get("status") == "pending":
                            send_deposit_notification(dep_id, item)

                for wd_id, item in withdrawals.items():
                    if wd_id not in notified_withdrawals and isinstance(item, dict):
                        notified_withdrawals.add(wd_id)
                        if item.get("status") == "pending":
                            send_withdraw_notification(wd_id, item)

        except Exception as e:
            print("Polling error:", e)

        time.sleep(3)


@bot.callback_query_handler(func=lambda call: True)
def handle_admin_callback(call):
    if call.message.chat.id != ADMIN_CHAT_ID:
        bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
        return

    data = call.data or ""
    parts = data.split(":", 1)
    if len(parts) != 2:
        return

    action, req_id = parts

    try:
        if action == "dep_app":
            item = fb_get(f"deposits/{req_id}")
            if not item or item.get("status") != "pending":
                bot.answer_callback_query(call.id, "Already processed or not found.", show_alert=True)
                return
            user_id = str(item.get("userId"))
            amount = float(item.get("amount", 0))
            new_bal = fb_add_balance(user_id, amount)
            fb_patch(f"deposits/{req_id}", {"status": "approved", "processedAt": int(time.time() * 1000)})
            bot.edit_message_text(
                call.message.text + f"\n\n✅ *Approved!* New Balance: *{new_bal:.2f} Birr*",
                call.message.chat.id,
                call.message.message_id,
                parse_mode="Markdown"
            )
            bot.answer_callback_query(call.id, "Deposit approved & balance credited.")

        elif action == "dep_rej":
            item = fb_get(f"deposits/{req_id}")
            if not item or item.get("status") != "pending":
                bot.answer_callback_query(call.id, "Already processed or not found.", show_alert=True)
                return
            fb_patch(f"deposits/{req_id}", {"status": "rejected", "processedAt": int(time.time() * 1000)})
            bot.edit_message_text(
                call.message.text + "\n\n❌ *Rejected.*",
                call.message.chat.id,
                call.message.message_id,
                parse_mode="Markdown"
            )
            bot.answer_callback_query(call.id, "Deposit rejected.")

        elif action == "wd_app":
            item = fb_get(f"withdrawals/{req_id}")
            if not item or item.get("status") != "pending":
                bot.answer_callback_query(call.id, "Already processed or not found.", show_alert=True)
                return
            fb_patch(f"withdrawals/{req_id}", {"status": "approved", "processedAt": int(time.time() * 1000)})
            bot.edit_message_text(
                call.message.text + "\n\n✅ *Withdrawal Marked Paid!*",
                call.message.chat.id,
                call.message.message_id,
                parse_mode="Markdown"
            )
            bot.answer_callback_query(call.id, "Withdrawal marked paid.")

        elif action == "wd_rej":
            item = fb_get(f"withdrawals/{req_id}")
            if not item or item.get("status") != "pending":
                bot.answer_callback_query(call.id, "Already processed or not found.", show_alert=True)
                return
            user_id = str(item.get("userId"))
            amount = float(item.get("amount", 0))
            new_bal = fb_add_balance(user_id, amount)
            fb_patch(f"withdrawals/{req_id}", {"status": "rejected", "processedAt": int(time.time() * 1000)})
            bot.edit_message_text(
                call.message.text + f"\n\n↩️ *Rejected & Refunded!* Balance: *{new_bal:.2f} Birr*",
                call.message.chat.id,
                call.message.message_id,
                parse_mode="Markdown"
            )
            bot.answer_callback_query(call.id, "Withdrawal rejected & balance refunded.")

    except Exception as e:
        bot.answer_callback_query(call.id, f"Error: {e}", show_alert=True)


@bot.message_handler(commands=["start", "id"])
def send_chat_id(message):
    bot.reply_to(message, f"Chat ID: `{message.chat.id}`", parse_mode="Markdown")


if __name__ == "__main__":
    watcher_thread = threading.Thread(target=poll_firebase_transactions, daemon=True)
    watcher_thread.start()
    print("Reche Bingo Admin Notification Bot running...")
    bot.infinity_polling(skip_pending=True)
