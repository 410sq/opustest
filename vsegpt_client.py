import aiohttp
import logging
from config import VSGPT_API_KEY, VSGPT_API_URL, COMMENT_PROMPT

logger = logging.getLogger(__name__)


class VsGPTClient:
    def __init__(self):
        self.api_key = VSGPT_API_KEY
        self.api_url = VSGPT_API_URL

    async def generate_comment(self, post_text: str) -> str:
        if not self.api_key:
            logger.error("VsGPT API ключ не установлен")
            return "интересно"

        prompt = COMMENT_PROMPT.format(post_text=post_text[:1000])

        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }

        payload = {
            'model': 'openai/gpt-4o-mini',
            'messages': [
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            'max_tokens': 50,
            'temperature': 0.9
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f'{self.api_url}/chat/completions',
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        comment = data['choices'][0]['message']['content'].strip()
                        logger.info(f"Сгенерирован комментарий: {comment}")
                        return comment
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка VsGPT API: {response.status} - {error_text}")
                        return "интересно"
        except Exception as e:
            logger.error(f"Исключение при генерации комментария: {e}")
            return "хм, интересно"
