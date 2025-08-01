import requests
import time
import firebase_admin
from firebase_admin import credentials, db

# Public Bot Token (যেখানে সবাই সাইন-আপ করবে)
PUBLIC_TOKEN = "8481292967:AAFScdhliNb275incCE6_32eUYEG6u1D6Ec"

# Admin Bot Token (যেটা দিয়ে Admin সব user দেখতে পারবে)
ADMIN_TOKEN = "8197855695:AAEKgNAsDbQ2XJaKRVA-4NjoXvOkLTloh_8"

# Telegram API URLs
PUBLIC_URL = f"https://api.telegram.org/bot{PUBLIC_TOKEN}"
ADMIN_URL = f"https://api.telegram.org/bot{ADMIN_TOKEN}"

# Firebase সংযোগ
cred = credentials.Certificate("serviceAccountKey.json")  # তোমার JSON key ফাইলের নাম দাও
firebase_admin.initialize_app(cred, {
    "databaseURL": "https://user-36b92-default-rtdb.firebaseio.com/"
})

ref = db.reference("users")

user_state = {}
admin_state = {}

# Telegram update নেওয়ার ফাংশন
def get_updates(url, offset=None):
    api_url = f"{url}/getUpdates?timeout=100"
    if offset:
        api_url += f"&offset={offset}"
    return requests.get(api_url).json()

# Telegram-এ মেসেজ পাঠানোর ফাংশন
def send_message(url, chat_id, text, reply_markup=None):
    api_url = f"{url}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    requests.post(api_url, json=payload)

# Main Menu
def main_menu(url, chat_id):
    reply_markup = {
        "keyboard": [
            [{"text": "📦 All Service"}, {"text": "🛠 Support"}],
            [{"text": "👤 My Profile"}]
        ],
        "resize_keyboard": True
    }
    send_message(url, chat_id, "⬇️ নিচের মেনু থেকে অপশন বাছাই করুন", reply_markup=json.dumps(reply_markup))

# Public Bot চালানো
def run_public_bot():
    print("🚀 Public Bot Started...")
    last_update_id = None

    while True:
        updates = get_updates(PUBLIC_URL, last_update_id)
        if "result" in updates:
            for update in updates["result"]:
                last_update_id = update["update_id"] + 1
                if "message" not in update:
                    continue

                chat_id = update["message"]["chat"]["id"]
                text = update["message"].get("text", "")

                if text == "/start":
                    reply_markup = {
                        "keyboard": [[{"text": "/signup"}, {"text": "/signin"}]],
                        "resize_keyboard": True
                    }
                    send_message(PUBLIC_URL, chat_id,
                                 "✨ আমাদের বটে আপনাকে স্বাগতম ✨\n🤖 Bot Developer: @bht_community\n🛡️ Bot Secure: @nationalcyberteam\nপ্রথমে sign-up অথবা sign-in করে বট ব্যবহার করুন",
                                 reply_markup=json.dumps(reply_markup))

                # এখানে signup / signin এর লজিক লিখতে হবে (Firebase এ ডাটা save করবে)
                # ...


# Admin Bot চালানো
def run_admin_bot():
    print("🚀 Admin Bot Started...")
    last_update_id = None

    while True:
        updates = get_updates(ADMIN_URL, last_update_id)
        if "result" in updates:
            for update in updates["result"]:
                last_update_id = update["update_id"] + 1
                if "message" not in update:
                    continue

                chat_id = update["message"]["chat"]["id"]
                text = update["message"].get("text", "")

                if text.startswith("/user "):
                    username = text.split(" ", 1)[1]
                    user_data = ref.child(username).get()
                    if user_data:
                        msg = (
                            f"👤 Username: {username}\n"
                            f"📅 Join Date: {user_data.get('join_date', 'N/A')}\n"
                            f"💰 Balance: {user_data.get('balance', 0)}\n"
                            f"🛠 Services Used: {user_data.get('services_used', 0)}"
                        )
                        send_message(ADMIN_URL, chat_id, msg)
                    else:
                        send_message(ADMIN_URL, chat_id, "❌ এই Username পাওয়া যায়নি!")

                elif text == "/alluser":
                    all_users = ref.get()
                    if all_users:
                        msg = "📋 সমস্ত ইউজারের লিস্ট:\n\n"
                        for u, data in all_users.items():
                            msg += f"👤 {u} | 💰 {data.get('balance', 0)}\n"
                        send_message(ADMIN_URL, chat_id, msg)
                    else:
                        send_message(ADMIN_URL, chat_id, "❌ কোনো ইউজার পাওয়া যায়নি!")

# দুটি বট একসাথে চালানো
import threading

t1 = threading.Thread(target=run_public_bot)
t2 = threading.Thread(target=run_admin_bot)

t1.start()
t2.start()