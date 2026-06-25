import os
import logging
import tempfile
import yt_dlp
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes, CommandHandler

BOT_TOKEN = os.environ.get("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def is_supported_url(url: str) -> bool:
    return any(domain in url for domain in ["tiktok.com", "instagram.com", "instagr.am"])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 أهلاً! أنا بوت تحميل الفيديوهات\n\n"
        "📥 أرسل لي رابط من:\n"
        "• TikTok\n"
        "• Instagram (Reels / Posts)\n\n"
        "وسأرسل لك الفيديو مباشرة! 🎬"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if not text.startswith("http"):
        await update.message.reply_text("❗ أرسل رابط صحيح يبدأ بـ http")
        return

    if not is_supported_url(text):
        await update.message.reply_text("⚠️ الرابط غير مدعوم. أرسل رابط TikTok أو Instagram فقط.")
        return

    msg = await update.message.reply_text("⏳ جاري التحميل...")

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "%(id)s.%(ext)s")

            ydl_opts = {
                "outtmpl": output_path,
                "format": "mp4/best[ext=mp4]/best",
                "quiet": True,
                "no_warnings": True,
                "noplaylist": True,
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(text, download=True)
                filename = ydl.prepare_filename(info)

                if not os.path.exists(filename):
                    files = os.listdir(tmpdir)
                    if files:
                        filename = os.path.join(tmpdir, files[0])

            await msg.delete()

            with open(filename, "rb") as video_file:
                await update.message.reply_video(
                    video=video_file,
                    caption="✅ تم التحميل!",
                    supports_streaming=True,
                )

    except Exception as e:
        logger.error(f"Error: {e}")
        await msg.edit_text("❌ فشل التحميل. تأكد من صحة الرابط أو جرب لاحقاً.")


def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN غير موجود!")
    
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ البوت يعمل...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
