from dotenv import load_dotenv
import os

load_dotenv()

TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
DATABASE_PATH = os.getenv('DATABASE_PATH', './app/db/data.db')

if TELEGRAM_TOKEN is None:
    raise RuntimeError('TELEGRAM_TOKEN not set in .env')