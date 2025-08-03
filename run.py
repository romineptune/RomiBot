# run.py
import os
from dotenv import load_dotenv

from src.nlp_service import NlpService
from src.telegram_bot import TelegramBot

def main() -> None:
    load_dotenv()  # opcional: lee .env si existe
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("Falta BOT_TOKEN (definilo en .env o variable de entorno).")

    # Inyección de dependencias: el bot recibe el servicio NLP
    nlp = NlpService(model_name=os.getenv("SPACY_MODEL", "es_core_news_sm"))
    bot = TelegramBot(token=token, nlp_service=nlp)

    # Arranque
    bot.run_polling()

if __name__ == "__main__":
    main()
