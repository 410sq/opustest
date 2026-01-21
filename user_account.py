import asyncio
import random
import logging
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, FloodWaitError
from telethon.tl.types import Message
from config import API_ID, API_HASH, MIN_COMMENT_DELAY, MAX_COMMENT_DELAY
import database

logger = logging.getLogger(__name__)


class UserAccount:
    def __init__(self, user_id: int):
        self.user_id = user_id
        self.client = None
        self.account = None

    async def initialize(self):
        self.account = database.get_active_account(self.user_id)
        if not self.account:
            return False

        session_string = self.account.session_data
        self.client = TelegramClient(
            f'sessions/user_{self.user_id}',
            API_ID,
            API_HASH
        )

        try:
            await self.client.connect()
            if not await self.client.is_user_authorized():
                logger.error(f"Аккаунт пользователя {self.user_id} не авторизован")
                return False
            return True
        except Exception as e:
            logger.error(f"Ошибка инициализации аккаунта: {e}")
            return False

    async def get_dialogs(self):
        if not self.client:
            return []

        try:
            dialogs = await self.client.get_dialogs()
            result = []
            for dialog in dialogs:
                if dialog.is_channel or dialog.is_group:
                    result.append({
                        'id': dialog.id,
                        'title': dialog.title,
                        'username': dialog.entity.username if hasattr(dialog.entity, 'username') else None
                    })
            return result
        except Exception as e:
            logger.error(f"Ошибка получения диалогов: {e}")
            return []

    async def join_channel(self, channel_id: int):
        if not self.client:
            return False

        try:
            await self.client.get_entity(channel_id)
            logger.info(f"Уже в канале {channel_id}")
            return True
        except Exception as e:
            logger.error(f"Ошибка вступления в канал {channel_id}: {e}")
            return False

    async def get_recent_posts(self, channel_id: int, limit: int = 5):
        if not self.client:
            return []

        try:
            messages = await self.client.get_messages(channel_id, limit=limit)
            posts = []
            for msg in messages:
                if isinstance(msg, Message) and msg.text:
                    posts.append({
                        'id': msg.id,
                        'text': msg.text,
                        'date': msg.date
                    })
            return posts
        except Exception as e:
            logger.error(f"Ошибка получения постов из канала {channel_id}: {e}")
            return []

    async def send_comment(self, channel_id: int, post_id: int, comment_text: str):
        if not self.client:
            return False, "Клиент не инициализирован"

        try:
            await self.client.send_message(
                channel_id,
                comment_text,
                comment_to=post_id
            )
            logger.info(f"Комментарий отправлен в канал {channel_id}, пост {post_id}")
            return True, None
        except FloodWaitError as e:
            error_msg = f"FloodWait: нужно подождать {e.seconds} секунд"
            logger.error(error_msg)
            return False, error_msg
        except Exception as e:
            error_msg = f"Ошибка отправки комментария: {str(e)}"
            logger.error(error_msg)
            return False, error_msg

    async def disconnect(self):
        if self.client:
            await self.client.disconnect()


async def create_session(phone: str, user_id: int, code_callback):
    client = TelegramClient(f'sessions/user_{user_id}', API_ID, API_HASH)

    try:
        await client.connect()

        if not await client.is_user_authorized():
            await client.send_code_request(phone)
            logger.info(f"Код отправлен на номер {phone}")

            code = await code_callback()
            if not code:
                return None, "Код не получен"

            try:
                await client.sign_in(phone, code)
            except SessionPasswordNeededError:
                return None, "Требуется пароль 2FA (не поддерживается в MVP)"

        session_string = client.session.save()
        await client.disconnect()

        account = database.create_account(user_id, phone, session_string)
        logger.info(f"Аккаунт создан для пользователя {user_id}")

        return account, None

    except Exception as e:
        logger.error(f"Ошибка создания сессии: {e}")
        await client.disconnect()
        return None, str(e)


async def process_commenting_task(user_id: int, task_id: int, vsegpt_client):
    user_account = UserAccount(user_id)

    if not await user_account.initialize():
        logger.error("Не удалось инициализировать аккаунт")
        return {
            'success': False,
            'message': 'Не удалось инициализировать аккаунт'
        }

    task = database.Task.get_by_id(task_id)
    channels = task.get_channels()

    total_comments = 0
    success_comments = 0
    failed_comments = 0

    for channel_info in channels:
        channel_id = channel_info['id']
        channel_title = channel_info['title']

        logger.info(f"Обработка канала: {channel_title} ({channel_id})")

        await user_account.join_channel(channel_id)

        posts = await user_account.get_recent_posts(channel_id, limit=5)
        logger.info(f"Получено {len(posts)} постов из канала {channel_title}")

        for post in posts:
            post_id = post['id']
            post_text = post['text']

            comment = await vsegpt_client.generate_comment(post_text)

            success, error = await user_account.send_comment(channel_id, post_id, comment)

            if success:
                status = 'success'
                success_comments += 1
            else:
                status = 'error'
                failed_comments += 1

            database.log_comment(
                task_id=task_id,
                channel_id=channel_id,
                post_id=post_id,
                comment_text=comment,
                status=status,
                error_message=error
            )

            total_comments += 1

            delay = random.uniform(MIN_COMMENT_DELAY, MAX_COMMENT_DELAY)
            await asyncio.sleep(delay)

    task.status = 'completed'
    task.save()

    await user_account.disconnect()

    return {
        'success': True,
        'total': total_comments,
        'success': success_comments,
        'failed': failed_comments
    }
