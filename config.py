import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
VSGPT_API_KEY = os.getenv('VSGPT_API_KEY')
VSGPT_API_URL = os.getenv('VSGPT_API_URL', 'https://api.vsegpt.ru/v1')
API_ID = os.getenv('API_ID')
API_HASH = os.getenv('API_HASH')
DATABASE_PATH = os.getenv('DATABASE_PATH', 'bot_database.db')
MIN_COMMENT_DELAY = int(os.getenv('MIN_COMMENT_DELAY', 1))
MAX_COMMENT_DELAY = int(os.getenv('MAX_COMMENT_DELAY', 3))

COMMENT_PROMPT = """Ты - обычный читатель в Telegram канале. Прочитай пост и напиши короткий естественный комментарий.

Правила:
- Пиши как обычный человек, не как бот
- 2-6 слов максимум
- Без эмодзи
- Можно использовать разговорные слова (блин, хм, ну, ага и т.д.)
- Комментарий должен быть по теме поста
- Пиши на том же языке, что и пост

Пост:
{post_text}

Напиши только комментарий, без дополнительных пояснений."""
