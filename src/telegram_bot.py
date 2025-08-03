# src/telegram_bot.py
from __future__ import annotations
from typing import List
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from .nlp_service import NlpService

TELEGRAM_MAX_MSG = 4096

def _format_tokens(rows) -> str:
    header = "📌 *Tokens (texto → lemma | POS)*\n"
    body = "\n".join(f"- {t} → {l} | {p}" for t, l, p in rows)
    return header + body

def _format_entities(rows) -> str:
    if not rows:
        return "🔎 *Entidades*: (ninguna detectada)"
    header = "🔎 *Entidades (texto | etiqueta)*\n"
    body = "\n".join(f"- {t} | {lbl}" for t, lbl in rows)
    return header + body

def _split_message(text: str) -> List[str]:
    """Divide un mensaje largo en chunks <= 4096 chars, respetando saltos de línea."""
    parts: List[str] = []
    while len(text) > TELEGRAM_MAX_MSG:
        cut = text.rfind("\n", 0, TELEGRAM_MAX_MSG)
        if cut == -1:
            cut = TELEGRAM_MAX_MSG
        parts.append(text[:cut])
        text = text[cut:]
    if text:
        parts.append(text)
    return parts

class TelegramBot:
    " "
    def __init__(self, token: str, nlp_service: NlpService) -> None:
        self.token = token
        self.nlp = nlp_service
        self.app = ApplicationBuilder().token(self.token).build()
        self._register_handlers()

    def _register_handlers(self) -> None:
        self.app.add_handler(CommandHandler("start", self.start))
        self.app.add_handler(CommandHandler("help", self.help))
        self.app.add_handler(CommandHandler("model", self.model))
        self.app.add_handler(CommandHandler("summarize", self.summarize))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.on_text))

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await update.message.reply_markdown_v2(
            "¡Hola, soy tu bot NLP! Enviame un texto y lo analizo con *SpaCy*.\n\n"
            "Comandos:\n"
            "• /model <nombre> — cambiar modelo (ej: es_core_news_sm)\n"
            "• /summarize — resume el último mensaje\n"
            "• /help — ayuda"
        )

    async def help(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await update.message.reply_text(
            "Ayuda:\n"
            "- Enviá cualquier texto y te devuelvo tokens y entidades.\n"
            "- /model es_core_news_sm  (o en_core_web_sm) para cambiar el modelo.\n"
            "- /summarize para un resumen simple del último mensaje."
        )

    async def model(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not context.args:
            await update.message.reply_text(
                f"Modelo actual: {self.nlp.model_name}\n"
                "Usá: /model es_core_news_sm  (o en_core_web_sm)"
            )
            return
        new_model = context.args[0]
        try:
            name = self.nlp.switch_model(new_model)
            await update.message.reply_text(f"✅ Modelo cambiado a: {name}")
        except Exception as e:
            await update.message.reply_text(f"❌ No pude cambiar el modelo: {e}")

    async def summarize(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        # Usa el último mensaje de ese chat si existe en el contexto (simple)
        # Si no, resume el texto del propio comando (sin args).
        text = context.chat_data.get("last_text") or update.message.text or ""
        if not text.strip():
            await update.message.reply_text("No tengo texto previo para resumir.")
            return
        summary = self.nlp.summarize(text)
        await update.message.reply_text(summary[:TELEGRAM_MAX_MSG])

    async def on_text(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        text = update.message.text
        # guardamos el último texto para /summarize
        context.chat_data["last_text"] = text

        tokens = self.nlp.analyze_tokens(text)
        ents = self.nlp.extract_entities(text)

        msg = _format_tokens(tokens) + "\n\n" + _format_entities(ents)
        # dividimos si excede el límite
        for chunk in _split_message(msg):
            await update.message.reply_markdown_v2(chunk.replace("-", "\\-"))

    def run_polling(self) -> None:
        print("Bot corriendo con polling…")
        self.app.run_polling(close_loop=False)
