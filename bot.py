import os
import json
import pytz
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from flask import Flask
from apscheduler.schedulers.background import BackgroundScheduler
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# 初始化 Flask
app = Flask(__name__)

@app.route('/')
def home():
    return "Telegram Feedback Bot is running!"

# 初始化 Google Sheets
google_creds_str = os.getenv("GOOGLE_CREDENTIALS_JSON")
if not google_creds_str:
    raise ValueError("❌ 缺少 GOOGLE_CREDENTIALS_JSON，請在平台環境變數中設定。")

try:
    creds_dict = json.loads(google_creds_str)
except json.JSONDecodeError as e:
    raise ValueError(f"❌ GOOGLE_CREDENTIALS_JSON 格式錯誤: {e}")

scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
client = gspread.authorize(creds)

# 初始化 Telegram Bot
BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("❌ 缺少 BOT_TOKEN，請在平台環境變數中設定。")

application = ApplicationBuilder().token(BOT_TOKEN).build()

# 指令處理
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 歡迎使用 Feedback Bot！請輸入您的意見。")

async def feedback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    sheet = client.open("Telegram Feedback").sheet1
    sheet.append_row([update.message.from_user.username, text])
    await update.message.reply_text("✅ 已收到您的回饋，感謝！")

application.add_handler(CommandHandler("start", start))
application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, feedback))

# 啟動排程器（例如定期保活）
scheduler = BackgroundScheduler(timezone=pytz.timezone("Asia/Taipei"))
scheduler.start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    import threading
    threading.Thread(target=lambda: application.run_polling()).start()
    app.run(host="0.0.0.0", port=port)
