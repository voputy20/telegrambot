import telebot
import pyotp
import re
import time
from telebot import types

TOKEN = "8866832918:AAGg5I0h6BFWZCiQY7V_tvDMCMBoCGQF8iI"

# =========================
# FORCE JOIN CHANNEL
# =========================
FORCE_CHANNEL = "@workzone2026"

# =========================
# GROUP / CHANNEL LINK
# =========================
GROUP_LINK = "https://t.me/workzone2026"

# =========================
# BOT LINK
# =========================
BOT_LINK = "https://t.me/Key_Generatorly_bot"

# =========================
# LOG CHANNEL ID
# =========================
LOG_CHANNEL = -1003959653587

bot = telebot.TeleBot(TOKEN)

# =========================
# USER MODE
# =========================
user_mode = {}

# =========================
# USER DATA
# =========================
user_data = {}

# =========================
# HISTORY EXPIRE
# =========================
HISTORY_EXPIRE = 86400


# =========================
# CREATE USER
# =========================
def create_user(chat_id):

    if chat_id not in user_data:

        user_data[chat_id] = {
            "2fa_count": 0,
            "fb_count": 0,
            "history": [],
            "results": []
        }


# =========================
# CHECK JOIN
# =========================
def check_join(user_id):

    try:

        member = bot.get_chat_member(
            FORCE_CHANNEL,
            user_id
        )

        return member.status in [
            "member",
            "administrator",
            "creator"
        ]

    except:
        return False


# =========================
# SAVE RESULT
# =========================
def save_result(chat_id, msg_id):

    create_user(chat_id)

    user_data[chat_id]["results"].append(msg_id)


# =========================
# CLEAN CHAT
# =========================
def clean_chat(chat_id, user_msg_id=None):

    create_user(chat_id)

    # DELETE USER COMMAND
    if user_msg_id:

        try:
            bot.delete_message(chat_id, user_msg_id)
        except:
            pass

    # DELETE OLD RESULT
    try:

        old_results = user_data[chat_id]["results"][:-1]

        for msg_id in old_results:

            try:
                bot.delete_message(chat_id, msg_id)
                time.sleep(0.1)
            except:
                pass

        # KEEP LAST RESULT
        if user_data[chat_id]["results"]:

            user_data[chat_id]["results"] = [
                user_data[chat_id]["results"][-1]
            ]

    except:
        pass


# =========================
# CLEAN HISTORY
# =========================
def clean_old_history(chat_id):

    create_user(chat_id)

    now = time.time()

    new_history = []

    for item in user_data[chat_id]["history"]:

        if now - item["time"] < HISTORY_EXPIRE:
            new_history.append(item)

    user_data[chat_id]["history"] = new_history


# =========================
# SAVE HISTORY
# =========================
def save_history(chat_id, text):

    create_user(chat_id)

    clean_old_history(chat_id)

    user_data[chat_id]["history"].append({
        "text": text,
        "time": time.time()
    })


# =========================
# MAIN MENU
# =========================
def main_menu(chat_id):

    markup = types.ReplyKeyboardMarkup(
        resize_keyboard=True,
        one_time_keyboard=False,
        is_persistent=True
    )

    btn1 = types.KeyboardButton(
        "🛠 2FA Key Generator"
    )

    btn2 = types.KeyboardButton(
        "📲 Facebook ID 🔍"
    )

    btn3 = types.KeyboardButton(
        "⚙ Account"
    )

    btn4 = types.KeyboardButton(
        "⏳ History"
    )

    btn5 = types.KeyboardButton(
        "🎯 Work Zone"
    )

    markup.row(btn1, btn2)
    markup.row(btn3, btn4)
    markup.row(btn5)

    bot.send_message(
        chat_id,
        """♨️WELCOME ➡️

🛠 2Fa Key Generator Bot®""",
        reply_markup=markup
    )


# =========================
# JOIN MESSAGE
# =========================
def send_join_message(chat_id):

    markup = types.InlineKeyboardMarkup()

    join_btn = types.InlineKeyboardButton(
        text="📢 JOIN CHANNEL",
        url=GROUP_LINK
    )

    verify_btn = types.InlineKeyboardButton(
        text="✅ VERIFY",
        callback_data="verify_join"
    )

    markup.add(join_btn)
    markup.add(verify_btn)

    msg = bot.send_message(
        chat_id,
        """🔒 Bot Locked

❌ আগে Channel Join করুন

✅ Join করে Verify Button চাপুন""",
        reply_markup=markup
    )

    save_result(chat_id, msg.message_id)


# =========================
# VERIFY BUTTON
# =========================
@bot.callback_query_handler(
    func=lambda call: call.data == "verify_join"
)
def verify_join(call):

    if check_join(call.from_user.id):

        bot.answer_callback_query(
            call.id,
            "✅ Verification Successful"
        )

        try:
            bot.delete_message(
                call.message.chat.id,
                call.message.message_id
            )
        except:
            pass

        user_mode[call.message.chat.id] = None

        main_menu(call.message.chat.id)

    else:

        bot.answer_callback_query(
            call.id,
            "❌ Join Channel First",
            show_alert=True
        )


# =========================
# SEND LOG
# =========================
def send_log(user, action, result):

    try:

        text = f"""
👤 {user.first_name}

⚡ {action}

📌 Result :
{result}
"""

        markup = types.InlineKeyboardMarkup()

        back_btn = types.InlineKeyboardButton(
            text="💼 BACK TO WORK",
            url=BOT_LINK
        )

        markup.add(back_btn)

        bot.send_message(
            LOG_CHANNEL,
            text,
            reply_markup=markup
        )

    except:
        pass


# =========================
# START
# =========================
@bot.message_handler(commands=['start'])
def start(message):

    chat_id = message.chat.id

    create_user(chat_id)

    clean_chat(chat_id, message.message_id)

    if not check_join(chat_id):

        send_join_message(chat_id)
        return

    user_mode[chat_id] = None

    main_menu(chat_id)


# =========================
# WORK ZONE
# =========================
@bot.message_handler(
    func=lambda m: m.text == "🎯 Work Zone"
)
def workzone(message):

    if not check_join(message.chat.id):

        send_join_message(message.chat.id)
        return

    chat_id = message.chat.id

    clean_chat(chat_id, message.message_id)

    markup = types.InlineKeyboardMarkup()

    open_btn = types.InlineKeyboardButton(
        text="🚦 Active Worker",
        url=GROUP_LINK
    )

    restart_btn = types.InlineKeyboardButton(
        text="♻️ Restart Bot",
        url=f"{BOT_LINK}?start=restart"
    )

    markup.add(open_btn)
    markup.add(restart_btn)

    msg = bot.send_message(
        chat_id,
        """🚀 WORK ZONE

✅ এখানে সকল আপডেট পাবেন
✅ Active Member দের সাথে কাজ করতে পারবেন
✅ Important পোস্ট দেখতে পারবেন""",
        reply_markup=markup
    )

    save_result(chat_id, msg.message_id)


# =========================
# 2FA OPTION
# =========================
@bot.message_handler(
    func=lambda m: m.text == "🛠 2FA Key Generator"
)
def twofa(message):

    if not check_join(message.chat.id):

        send_join_message(message.chat.id)
        return

    chat_id = message.chat.id

    clean_chat(chat_id, message.message_id)

    user_mode[chat_id] = "2fa"

    msg = bot.send_message(
        chat_id,
        "📩 আপনার 2FA Secret Key পাঠান"
    )

    save_result(chat_id, msg.message_id)


# =========================
# FACEBOOK OPTION
# =========================
@bot.message_handler(
    func=lambda m: m.text == "📲 Facebook ID 🔍"
)
def fbid(message):

    if not check_join(message.chat.id):

        send_join_message(message.chat.id)
        return

    chat_id = message.chat.id

    clean_chat(chat_id, message.message_id)

    user_mode[chat_id] = "fb"

    msg = bot.send_message(
        chat_id,
        "👤 আপনার Facebook Profile Link পাঠান"
    )

    save_result(chat_id, msg.message_id)


# =========================
# ACCOUNT
# =========================
@bot.message_handler(
    func=lambda m: m.text == "⚙ Account"
)
def account(message):

    if not check_join(message.chat.id):

        send_join_message(message.chat.id)
        return

    chat_id = message.chat.id

    clean_chat(chat_id, message.message_id)

    data = user_data[chat_id]

    text = f"""
⚙ Your Account

🛠 Total 2FA Generated : {data['2fa_count']}

👥 Total Facebook UID : {data['fb_count']}
"""

    msg = bot.send_message(
        chat_id,
        text
    )

    save_result(chat_id, msg.message_id)


# =========================
# HISTORY
# =========================
@bot.message_handler(
    func=lambda m: m.text == "⏳ History"
)
def history(message):

    if not check_join(message.chat.id):

        send_join_message(message.chat.id)
        return

    chat_id = message.chat.id

    clean_chat(chat_id, message.message_id)

    clean_old_history(chat_id)

    text = "⚠️ 24 ঘন্টা পর History Delete হবে\n\n"

    history_data = user_data[chat_id]["history"]

    if not history_data:

        text += "❌ কোনো History নেই"

    else:

        for i, item in enumerate(
            history_data,
            start=1
        ):

            text += f"{i}. {item['text']}\n\n"

    msg = bot.send_message(
        chat_id,
        text
    )

    save_result(chat_id, msg.message_id)


# =========================
# MAIN PROCESS
# =========================
@bot.message_handler(func=lambda m: True)
def process(message):

    if not check_join(message.chat.id):

        send_join_message(message.chat.id)
        return

    chat_id = message.chat.id

    clean_chat(chat_id, message.message_id)

    mode = user_mode.get(chat_id)

    # =========================
    # 2FA PROCESS
    # =========================
    if mode == "2fa":

        try:

            secret = message.text.replace(
                " ",
                ""
            )

            code = pyotp.TOTP(secret).now()

            user_data[chat_id]["2fa_count"] += 1

            save_history(
                chat_id,
                f"2FA Code : {code}"
            )

            send_log(
                message.from_user,
                "2FA Generate",
                code
            )

            markup = types.InlineKeyboardMarkup()

            copy_btn = types.InlineKeyboardButton(
                text=f"📋 Copy Code : {code}",
                copy_text=types.CopyTextButton(code)
            )

            markup.add(copy_btn)

            msg = bot.send_message(
                chat_id,
                f"🗝 আপনার 2FA Code\n\n`{code}`",
                parse_mode="Markdown",
                reply_markup=markup
            )

            save_result(
                chat_id,
                msg.message_id
            )

        except:

            msg = bot.send_message(
                chat_id,
                "❌ ভুল 2FA Key"
            )

            save_result(
                chat_id,
                msg.message_id
            )

    # =========================
    # FACEBOOK UID PROCESS
    # =========================
    elif mode == "fb":

        try:

            link = message.text

            fb_id = None

            match = re.search(
                r"id=(\d+)",
                link
            )

            if match:
                fb_id = match.group(1)

            match2 = re.search(
                r"profile\.php\?id=(\d+)",
                link
            )

            if match2:
                fb_id = match2.group(1)

            match3 = re.search(
                r"facebook\.com/(\d+)",
                link
            )

            if match3:
                fb_id = match3.group(1)

            if fb_id:

                user_data[chat_id]["fb_count"] += 1

                save_history(
                    chat_id,
                    f"Facebook UID : {fb_id}"
                )

                send_log(
                    message.from_user,
                    "Facebook UID",
                    fb_id
                )

                markup = types.InlineKeyboardMarkup()

                copy_btn = types.InlineKeyboardButton(
                    text=f"📋 Copy UID : {fb_id}",
                    copy_text=types.CopyTextButton(fb_id)
                )

                markup.add(copy_btn)

                msg = bot.send_message(
                    chat_id,
                    f"🆔 আপনার Facebook UID\n\n`{fb_id}`",
                    parse_mode="Markdown",
                    reply_markup=markup
                )

                save_result(
                    chat_id,
                    msg.message_id
                )

            else:

                msg = bot.send_message(
                    chat_id,
                    "❌ ভুল Facebook Link"
                )

                save_result(
                    chat_id,
                    msg.message_id
                )

        except:

            msg = bot.send_message(
                chat_id,
                "❌ Error"
            )

            save_result(
                chat_id,
                msg.message_id
            )


print("Bot Running...")

while True:

    try:

        bot.infinity_polling(
            timeout=30,
            long_polling_timeout=30
        )

    except Exception as e:

        print(e)

        time.sleep(5)