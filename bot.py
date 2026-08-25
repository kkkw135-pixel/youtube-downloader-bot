import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

TOKEN = "8976722669:AAEWut7zG_J1wUR1F9gO02-T1P8qMri6LTs"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك في بوت تحميل فيديوهات يوتيوب! 🎬\n\nأرسل لي رابط الفيديو وسأقوم بتحميله وإرساله لك."
    )

async def download_youtube_video(url: str, output_path: str):
    ydl_opts = {
        'format': 'best[ext=mp4]/best',
        'outtmpl': output_path,
        'quiet': True,
        'max_filesize': 50 * 1024 * 1024
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    
    if "youtube.com" not in url and "youtu.be" not in url:
        await update.message.reply_text("❌ يرجى إرسال رابط يوتيوب صحيح.")
        return

    msg = await update.message.reply_text("⏳ جاري تحميل الفيديو، يرجى الانتظار...")
    file_path = f"video_{update.message.message_id}.mp4"

    try:
        await download_youtube_video(url, file_path)
        await update.message.reply_text("📤 جاري رفع الفيديو إلى تليجرام...")
        with open(file_path, 'rb') as video_file:
            await update.message.reply_video(video=video_file)
        await msg.delete()

    except Exception as e:
        await msg.edit_text("❌ حدث خطأ! قد يكون حجم الفيديو أكبر من 50 ميجابايت أو الرابط غير مدعوم.")
        print(f"Error: {e}")

    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("✅ البوت يعمل الآن...")
    app.run_polling()

if __name__ == '__main__':
    main()
  
