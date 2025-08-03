# src/telegram_bot.py
import os
import tempfile
import asyncio

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from telegram.error import InvalidToken

from src.nlp_service import NlpService
from src.speech_service import SpeechService

class TelegramBot:
    MAX_MSG = 4096

    def __init__(self, token, nlp_service, speech_service=None):
        self.app = ApplicationBuilder().token(token).build()
        self.nlp = nlp_service
        self.speech = speech_service  # puede ser None
        self.app.add_handler(CommandHandler("start", self.start))
        # Texto
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.on_text))
        # Voz (nota de voz)
        if self.speech is not None:
            self.app.add_handler(MessageHandler(filters.VOICE, self.on_voice))


    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "Enviame texto o una nota de voz.\n"
            "- Texto: devuelvo tokens → lemma | POS.\n"
            "- Voz: primero transcribo (Whisper), luego analizo con SpaCy."
        )

    # --------- Método reutilizable (negocio) ---------
    async def _analyze_and_reply(self, update: Update, text):
        rows = self.nlp.analyze(text)
        lines = [f"- {t} → {l} | {p}" for t, l, p in rows][:80]
        msg = "\n".join(lines)
        await update.message.reply_text(msg[: self.MAX_MSG])

    # --------- Handlers ---------
    async def on_text(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        text = update.message.text
        await self._analyze_and_reply(update, text)

    async def on_voice(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if self.speech is None:
            await update.message.reply_text("Reconocimiento de voz no habilitado.")
            return

        status_msg = None
        ogg_path = None

        try:
            # 0) Mensaje de progreso (útil si el modelo es grande y tarda)
            status_msg = await update.message.reply_text("⏳ Recibí tu nota de voz. Transcribiendo…")

            # 1) Descargar OGG/Opus a un archivo temporal
            file_obj = await update.message.voice.get_file()
            with tempfile.NamedTemporaryFile(prefix="rb_", suffix=".ogg", delete=False) as tmp:
                ogg_path = tmp.name
            await file_obj.download_to_drive(ogg_path)

            # (Debug simple) Mostrar tamaño del archivo descargado
            try:
                size_kb = os.path.getsize(ogg_path) // 1024
                print(f"[on_voice] Archivo descargado: {ogg_path} ({size_kb} KB)")
            except Exception:
                pass

            # 2) Transcribir
            #    Si tenés un lock: text = await self._transcribe_with_lock(ogg_path)
            try:
                text = await asyncio.to_thread(self.speech.transcribe, ogg_path)
            except Exception as e:
                msg = str(e).lower()
                # Caso típico: falta onnxruntime para usar VAD
                if "onnxruntime" in msg and "vad" in msg:
                    help_msg = (
                        "❌ No pude transcribir porque falta `onnxruntime` para el filtro VAD.\n"
                        "• Instalá: `pip install onnxruntime`\n"
                        "• O desactivá VAD en SpeechService (usar `vad_filter=False`)."
                    )
                    if status_msg:
                        await status_msg.edit_text(help_msg)
                    else:
                        await update.message.reply_text(help_msg)
                    return
                # Otros casos: devolvemos el detalle
                raise

            # 3) Limpieza del temporal
            try:
                if ogg_path and os.path.exists(ogg_path):
                    os.remove(ogg_path)
            except Exception:
                pass

            # 4) Validación de texto
            if not text:
                if status_msg:
                    await status_msg.edit_text("No pude entender el audio.")
                else:
                    await update.message.reply_text("No pude entender el audio.")
                return

            # 5) Mostrar transcripción y análisis
            if status_msg:
                await status_msg.edit_text(f"🗣️ Transcripción:\n{text}")
            else:
                await update.message.reply_text(f"🗣️ Transcripción:\n{text}")

            await self._analyze_and_reply(update, text)

        except FileNotFoundError:
            # Suele indicar que FFmpeg no está en PATH
            err = "FFmpeg no está instalado o no está en el PATH. Instalalo y probá de nuevo."
            if status_msg:
                await status_msg.edit_text(err)
            else:
                await update.message.reply_text(err)

        except asyncio.CancelledError:
            # Permite que el framework cancele limpiamente si es necesario
            raise

        except Exception as e:
            # Último recurso: mostramos el error con un prefijo claro
            msg = f"⚠️ Ocurrió un error con el audio en on_voice:\n{e}"
            if status_msg:
                await status_msg.edit_text(msg)
            else:
                await update.message.reply_text(msg)

        finally:
            # Asegurar limpieza del archivo si quedó pendiente
            try:
                if ogg_path and os.path.exists(ogg_path):
                    os.remove(ogg_path)
            except Exception:
                pass

    def run_polling(self):
        print("Bot corriendo con polling…")
        try:
            self.app.run_polling()
        except InvalidToken:
            print("❌ BOT_TOKEN inválido o mal formateado.")
            print("   - Verificá que tenga un solo ':' (p. ej., 123456789:ABCDEF...).")
            print("   - Si persiste, regeneralo con @BotFather y pegalo de nuevo.")
        except Exception as e:
            print(f"⚠️ Error al iniciar el bot: {e}")
