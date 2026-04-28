from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from utils import get_answers, check, save_to_db

# ⚠️ TOKENINGIZNI SHU YERGA YOZING! ⚠️
TOKEN = "8725640164:AAGHzrh-tcbSGi-j6eBVoahF-G-V0WVFa-A"


# /start buyrug‘i
async def start(update: Update, context):
    await update.message.reply_text(
        "👋 Assalomu alaykum!\n\n"
        "Men SAT test javoblarini tekshiraman.\n\n"
        "Javoblaringizni quyidagicha yuboring:\n"
        "test_kodi*1-javob,2-javob,...,44-javob\n\n"
        "Misol: 196*a,b,c,...,d\n\n"
        "Yordam uchun: /help"
    )


# /help buyrug‘i
async def help_command(update: Update, context):
    await update.message.reply_text(
        "📝 JAVOB YUBORISH FORMATI:\n\n"
        "test_kodi*javoblar\n\n"
        "Misol: 196*a,b,c,d,...,a\n\n"
        "Qoidalar:\n"
        "• * belgisi test kodi va javoblarni ajratadi\n"
        "• Javoblar soni 44 ta bo‘lishi kerak\n"
        "• Javoblar vergul (,) bilan ajratiladi\n\n"
        "Bot faqat xatolaringizni aytadi, to‘g‘ri javobni ko‘rsatmaydi!"
    )


# Javoblarni tekshirish
async def check_answers(update: Update, context):
    message = update.message.text.strip()
    user = update.effective_user

    if "*" not in message:
        await update.message.reply_text(
            "❌ Xato format!\n\n"
            "To‘g‘ri ko‘rinish: 196*a,b,c,...\n"
            "/help - yordam olish uchun"
        )
        return

    parts = message.split("*")
    test_code = parts[0].strip()
    answers_text = parts[1].strip()

    user_answers = [a.strip() for a in answers_text.split(",") if a.strip()]

    correct_answers = get_answers(test_code)

    if correct_answers is None:
        from utils import load_answers
        all_tests = load_answers()
        available = ", ".join(all_tests.keys())
        await update.message.reply_text(
            f"❌ \"{test_code}\" test kodi topilmadi!\n\n"
            f"Mavjud testlar: {available}"
        )
        return

    if len(user_answers) != len(correct_answers):
        await update.message.reply_text(
            f"❌ Javoblar soni noto‘g‘ri!\n\n"
            f"Siz {len(user_answers)} ta yubordingiz.\n"
            f"Lekin {len(correct_answers)} ta bo‘lishi kerak."
        )
        return

    correct_count, wrong = check(user_answers, correct_answers)

    save_to_db(
        user.id,
        user.username or user.full_name,
        test_code,
        correct_count,
        len(correct_answers),
        wrong
    )

    total = len(correct_answers)
    if wrong:
        wrong_list = ", ".join(str(q) for q in wrong)
        result = (
            f"✅ NATIJA\n\n"
            f"📊 Test kodi: {test_code}\n"
            f"✅ To‘g‘ri javoblar: {correct_count}/{total}\n"
            f"❌ Xato savollar: {wrong_list}\n"
            f"📉 Xatolar soni: {len(wrong)} ta"
        )
    else:
        result = (
            f"🎉 AJOYIB!\n\n"
            f"📊 Test kodi: {test_code}\n"
            f"✅ To‘g‘ri javoblar: {correct_count}/{total}\n"
            f"Barcha javoblar to‘g‘ri!"
        )

    await update.message.reply_text(result)


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_answers))

    print("✅ Bot ishga tushdi!")
    print("To‘xtatish uchun Ctrl+C bosing")

    app.run_polling()


if __name__ == "__main__":
    main()