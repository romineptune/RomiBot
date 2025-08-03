# run.py
import os
from dotenv import load_dotenv

from src.nlp_service import NlpService
from src.telegram_bot import TelegramBot
from src.speech_service import SpeechService

def main():
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("Falta BOT_TOKEN (definilo en .env o variable de entorno).")

    model_name = os.getenv("SPACY_MODEL", "es_core_news_sm")
    whisper_model = os.getenv("WHISPER_MODEL", "large-v3")

    nlp = NlpService(model_name)
    speech = None
    try:
        speech = SpeechService(model_name=whisper_model, language="es")
        print("(Aviso) Voz habilitada")
    except Exception as e:
        print(f"(Aviso) Voz deshabilitada: {e}")

    bot = TelegramBot(token=token, nlp_service=nlp, speech_service=speech)
    bot.run_polling()

if __name__ == "__main__":
    main()
