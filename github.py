import os
import requests
import base64
import mimetypes
from telegram import Update
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext

TELEGRAM_TOKEN = "7981966330:AAFxMUvkOQlE3iVdONJXTv4CSehMQknPXt0"
GITHUB_TOKEN = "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"
USERNAME = "venommod52311-eng"
REPO_NAME = "venomodd"
BRANCH = "main"

headers = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}

def get_file_info(filepath):
    size = os.path.getsize(filepath)
    file_type, _ = mimetypes.guess_type(filepath)
    extension = os.path.splitext(filepath)[1]
    return size, file_type if file_type else extension

def file_exists(path):
    url = f"https://api.github.com/repos/{USERNAME}/{REPO_NAME}/contents/{path}"
    r = requests.get(url, headers=headers)
    if r.status_code == 200:
        return r.json()["sha"]
    return None

def upload_to_github(local_file, filename, replace=False):
    with open(local_file, "rb") as f:
        content = base64.b64encode(f.read()).decode()

    sha = file_exists(filename)

    if sha and not replace:
        return "⚠️ الملف موجود بالفعل.\nاستخدم /replace للتمكين من الاستبدال."

    data = {
        "message": "Upload via Telegram Bot",
        "content": content,
        "branch": BRANCH
    }

    if sha:
        data["sha"] = sha

    url = f"https://api.github.com/repos/{USERNAME}/{REPO_NAME}/contents/{filename}"
    r = requests.put(url, headers=headers, json=data)

    if r.status_code in [200, 201]:
        size, ftype = get_file_info(local_file)
        normal_url = f"https://github.com/{USERNAME}/{REPO_NAME}/blob/{BRANCH}/{filename}"
        raw_url = f"https://raw.githubusercontent.com/{USERNAME}/{REPO_NAME}/{BRANCH}/{filename}"

        return f"""✅ تم الرفع بنجاح

📦 الحجم: {size} bytes
📄 النوع: {ftype}

🔗 رابط الملف:
{normal_url}

🔗 رابط RAW:
{raw_url}
"""
    else:
        return f"❌ خطأ:\n{r.text}"

def delete_from_github(filename):
    sha = file_exists(filename)
    if not sha:
        return "❌ الملف غير موجود"

    data = {
        "message": "Delete via Telegram Bot",
        "sha": sha,
        "branch": BRANCH
    }

    url = f"https://api.github.com/repos/{USERNAME}/{REPO_NAME}/contents/{filename}"
    r = requests.delete(url, headers=headers, json=data)

    if r.status_code == 200:
        return "🗑️ تم حذف الملف بنجاح"
    else:
        return f"❌ خطأ:\n{r.text}"

def start(update: Update, context: CallbackContext):
    update.message.reply_text(
        "👋 أهلاً بك في بوت رفع GitHub\n\n"
        "📤 أرسل أي ملف لرفعه\n"
        "🔁 /replace لتمكين وضع الاستبدال\n"
        "🗑️ /delete filename لحذف ملف"
    )

def enable_replace(update: Update, context: CallbackContext):
    context.user_data["replace"] = True
    update.message.reply_text("🔁 وضع الاستبدال مفعل للملف القادم.")

def delete_file(update: Update, context: CallbackContext):
    if len(context.args) == 0:
        update.message.reply_text("اكتب اسم الملف بعد الأمر.")
        return
    filename = context.args[0]
    result = delete_from_github(filename)
    update.message.reply_text(result)

def handle_file(update: Update, context: CallbackContext):
    file = update.message.document
    if not file:
        return

    replace = context.user_data.get("replace", False)
    context.user_data["replace"] = False

    file_path = file.get_file().download()
    result = upload_to_github(file_path, file.file_name, replace)
    os.remove(file_path)

    update.message.reply_text(result)

def main():
    updater = Updater(TELEGRAM_TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("replace", enable_replace))
    dp.add_handler(CommandHandler("delete", delete_file))
    dp.add_handler(MessageHandler(Filters.document, handle_file))

    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()