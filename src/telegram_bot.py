# src/telegram_bot.py
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from telegram.error import InvalidToken  # <-- agregá esto
from src.nlp_service import NlpService

class TelegramBot:
    MAX_MSG = 4096

    def __init__(self, token, nlp_service):
        self.app = ApplicationBuilder().token(token).build()
        self.nlp = nlp_service
        self.app.add_handler(CommandHandler("start", self.start))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.on_text))

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text("Enviame un texto y te devuelvo tokens → lemma | POS.")

    async def on_text(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        text = update.message.text
        rows = self.nlp.analyze(text)
        lines = [f"- {t} → {l} | {p}" for t, l, p in rows][:80]
        msg = "\n".join(lines)
        await update.message.reply_text(msg[: self.MAX_MSG])

    def run_polling(self):
        print("Bot corriendo con polling…")
        try:
            self.app.run_polling()
        except InvalidToken:
            print("❌ BOT_TOKEN inválido o mal formateado.")
            print("   - Verificá que tenga un solo ':' (p. ej., 123456789:ABCDEF...).")
            print("   - Si persiste, regeneralo con @BotFather y pegalo de nuevo.")
        except Exception as e:
            # Por si aparece otro problema (network, DNS, etc.)
            print(f"⚠️ Error al iniciar el bot: {e}")
