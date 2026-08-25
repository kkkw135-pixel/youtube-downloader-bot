# youtube-downlimport os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp

# إعداد السجلات لمتابعة أي أخطاء
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# التوكن الخاص بك
TOKEN = "8976722669:AAEWut7zG_J1wUR1F9gO02-T1P8qMri6LTs"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """رسالة الترحيب عند تشغيل البوت"""
    await update.message.reply_text(
        "أهلاً بك في بوت تحميل فيديوهات يوتيوب! 🎬\n\nأرسل لي رابط الفيديو وسأقوم بتحميله وإرساله لك مباشرة."
    )

async def download_youtube_video(url: str, output_path: str):
    """دالة تحميل الفيديو باستخدام yt-dlp"""
    ydl_opts = {
        'format': 'best[ext=mp4]/best',  # اختيار أفضل جودة بصيغة mp4
        'outtmpl': output_path,          # مسار حفظ الملف
        'quiet': True,
        'max_filesize': 50 * 1024 * 1024 # حد أقصى 50 ميجابايت (بسبب قيود تليجرام)
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة الرابط وإرسال الفيديو"""
    url = update.message.text
    
    # التأكد من صحة الرابط
    if "youtube.com" not in url and "youtu.be" not in url:
        await update.message.reply_text("❌ يرجى إرسال رابط يوتيوب صحيح.")
        return

    msg = await update.message.reply_text("⏳ جاري تحميل الفيديو، يرجى الانتظار...")
    file_path = f"video_{update.message.message_id}.mp4"

    try:
        # تحميل الفيديو
        await download_youtube_video(url, file_path)
        
        # إرسال الفيديو للمستخدم
        await update.message.reply_text("📤 جاري رفع الفيديو إلى تليجرام...")
        with open(file_path, 'rb') as video_file:
            await update.message.reply_video(video=video_file)
            
        # حذف رسالة الانتظار
        await msg.delete()

    except Exception as e:
        await msg.edit_text("❌ حدث خطأ! قد يكون حجم الفيديو أكبر من 50 ميجابايت (حد تليجرام الأقصى) أو أن الرابط غير مدعوم.")
        print(f"Error: {e}")

    finally:
        # مسح الملف من الجهاز بعد الإرسال لتوفير المساحة
        if os.path.exists(file_path):
            os.remove(file_path)

def main():
    """تشغيل البوت"""
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ البوت يعمل الآن... اذهب للتطبيق وجرّب إرسال رابط!")
    app.run_polling()

if __name__ == '__main__':
    main()
  oader-bot
