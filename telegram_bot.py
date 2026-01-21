import logging
import asyncio
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from config import BOT_TOKEN
import database
from user_account import UserAccount, create_session, process_commenting_task
from vsegpt_client import VsGPTClient

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()
dp.include_router(router)

vsegpt_client = VsGPTClient()


class AddAccountStates(StatesGroup):
    waiting_for_phone = State()
    waiting_for_code = State()


class CreateTaskStates(StatesGroup):
    selecting_channels = State()


pending_codes = {}


@router.message(Command('start'))
async def cmd_start(message: Message):
    user_id = message.from_user.id
    account = database.get_active_account(user_id)

    if account:
        status_text = f"✅ Активный аккаунт: {account.phone}\n"
        status_text += f"Создан: {account.created_at.strftime('%Y-%m-%d %H:%M')}\n\n"
    else:
        status_text = "❌ Нет активного аккаунта\n\n"

    welcome_text = f"""👋 Привет! Я бот-траффер для Telegram.

{status_text}Доступные команды:
/add_account - добавить Telegram аккаунт
/new_task - создать задачу комментирования
/status - проверить статус аккаунта
/help - помощь"""

    await message.answer(welcome_text)


@router.message(Command('status'))
async def cmd_status(message: Message):
    user_id = message.from_user.id
    account = database.get_active_account(user_id)

    if account:
        tasks_count = database.Task.select().where(database.Task.account_id == account.id).count()
        status_text = f"""✅ Активный аккаунт

📱 Телефон: {account.phone}
📅 Создан: {account.created_at.strftime('%Y-%m-%d %H:%M')}
📊 Задач создано: {tasks_count}"""
    else:
        status_text = "❌ Нет активного аккаунта\n\nИспользуйте /add_account для добавления"

    await message.answer(status_text)


@router.message(Command('add_account'))
async def cmd_add_account(message: Message, state: FSMContext):
    await message.answer(
        "📱 Добавление Telegram аккаунта\n\n"
        "Отправьте номер телефона в международном формате:\n"
        "Пример: +79991234567"
    )
    await state.set_state(AddAccountStates.waiting_for_phone)


@router.message(AddAccountStates.waiting_for_phone)
async def process_phone(message: Message, state: FSMContext):
    phone = message.text.strip()

    if not phone.startswith('+'):
        await message.answer("❌ Номер должен начинаться с +\nПопробуйте еще раз:")
        return

    user_id = message.from_user.id
    await state.update_data(phone=phone)

    await message.answer("⏳ Отправляю код подтверждения...")

    async def code_callback():
        await message.answer(
            "📨 Код отправлен на ваш Telegram!\n\n"
            "Введите код подтверждения (например: 12345):"
        )
        await state.set_state(AddAccountStates.waiting_for_code)

        future = asyncio.Future()
        pending_codes[user_id] = future

        try:
            code = await asyncio.wait_for(future, timeout=120)
            return code
        except asyncio.TimeoutError:
            await message.answer("❌ Время ожидания кода истекло. Начните заново с /add_account")
            return None

    account, error = await create_session(phone, user_id, code_callback)

    if error:
        await message.answer(f"❌ Ошибка: {error}\n\nПопробуйте снова с /add_account")
        await state.clear()
    elif account:
        await message.answer(
            f"✅ Аккаунт успешно добавлен!\n\n"
            f"📱 Телефон: {account.phone}\n\n"
            f"Теперь вы можете создать задачу: /new_task"
        )
        await state.clear()


@router.message(AddAccountStates.waiting_for_code)
async def process_code(message: Message, state: FSMContext):
    code = message.text.strip()
    user_id = message.from_user.id

    if user_id in pending_codes and not pending_codes[user_id].done():
        pending_codes[user_id].set_result(code)
    else:
        await message.answer("❌ Ошибка: код не ожидается. Начните заново с /add_account")
        await state.clear()


@router.message(Command('new_task'))
async def cmd_new_task(message: Message, state: FSMContext):
    user_id = message.from_user.id
    account = database.get_active_account(user_id)

    if not account:
        await message.answer(
            "❌ Сначала добавьте аккаунт!\n\n"
            "Используйте команду /add_account"
        )
        return

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Комментирование", callback_data="task_commenting")]
    ])

    await message.answer(
        "📋 Создание новой задачи\n\n"
        "Выберите тип задачи:",
        reply_markup=keyboard
    )


@router.callback_query(F.data == "task_commenting")
async def task_commenting(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    account = database.get_active_account(user_id)

    task = database.create_task(user_id, account.id, 'commenting')

    await state.update_data(task_id=task.id)
    await state.set_state(CreateTaskStates.selecting_channels)

    await callback.message.edit_text("⏳ Загружаю список каналов...")

    user_account = UserAccount(user_id)
    if not await user_account.initialize():
        await callback.message.edit_text("❌ Не удалось загрузить каналы. Проверьте аккаунт.")
        await user_account.disconnect()
        return

    dialogs = await user_account.get_dialogs()
    await user_account.disconnect()

    if not dialogs:
        await callback.message.edit_text("❌ Не найдено доступных каналов/групп")
        return

    await state.update_data(available_channels=dialogs, selected_channels=[])

    keyboard_buttons = []
    for dialog in dialogs[:20]:
        keyboard_buttons.append([
            InlineKeyboardButton(
                text=f"☐ {dialog['title'][:30]}",
                callback_data=f"toggle_channel_{dialog['id']}"
            )
        ])

    keyboard_buttons.append([
        InlineKeyboardButton(text="✅ Начать комментирование", callback_data="start_commenting")
    ])

    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)

    await callback.message.edit_text(
        "📋 Выберите каналы для комментирования:\n\n"
        "Нажмите на канал, чтобы выбрать/отменить выбор",
        reply_markup=keyboard
    )


@router.callback_query(F.data.startswith("toggle_channel_"))
async def toggle_channel(callback: CallbackQuery, state: FSMContext):
    channel_id = int(callback.data.split("_")[-1])

    data = await state.get_data()
    selected_channels = data.get('selected_channels', [])
    available_channels = data.get('available_channels', [])

    if channel_id in selected_channels:
        selected_channels.remove(channel_id)
    else:
        selected_channels.append(channel_id)

    await state.update_data(selected_channels=selected_channels)

    keyboard_buttons = []
    for dialog in available_channels[:20]:
        is_selected = dialog['id'] in selected_channels
        checkbox = "☑" if is_selected else "☐"
        keyboard_buttons.append([
            InlineKeyboardButton(
                text=f"{checkbox} {dialog['title'][:30]}",
                callback_data=f"toggle_channel_{dialog['id']}"
            )
        ])

    keyboard_buttons.append([
        InlineKeyboardButton(text="✅ Начать комментирование", callback_data="start_commenting")
    ])

    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)

    await callback.message.edit_reply_markup(reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data == "start_commenting")
async def start_commenting(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    selected_channels = data.get('selected_channels', [])
    available_channels = data.get('available_channels', [])
    task_id = data.get('task_id')

    if not selected_channels:
        await callback.answer("❌ Выберите хотя бы один канал!", show_alert=True)
        return

    task = database.Task.get_by_id(task_id)
    channels_data = [
        {'id': ch['id'], 'title': ch['title']}
        for ch in available_channels
        if ch['id'] in selected_channels
    ]
    task.set_channels(channels_data)
    task.status = 'processing'
    task.save()

    await callback.message.edit_text(
        f"🚀 Запускаю комментирование!\n\n"
        f"Выбрано каналов: {len(selected_channels)}\n"
        f"Это может занять несколько минут..."
    )

    user_id = callback.from_user.id

    try:
        result = await process_commenting_task(user_id, task_id, vsegpt_client)

        if result['success']:
            await callback.message.answer(
                f"✅ Комментирование завершено!\n\n"
                f"📊 Статистика:\n"
                f"Всего комментариев: {result['total']}\n"
                f"Успешно: {result.get('success', 0)}\n"
                f"Ошибок: {result.get('failed', 0)}"
            )
        else:
            await callback.message.answer(
                f"❌ Ошибка при комментировании:\n{result.get('message', 'Неизвестная ошибка')}"
            )
    except Exception as e:
        logger.error(f"Ошибка при комментировании: {e}")
        await callback.message.answer(f"❌ Произошла ошибка: {str(e)}")

    await state.clear()


@router.message(Command('help'))
async def cmd_help(message: Message):
    help_text = """📖 Справка по командам:

/start - начало работы и просмотр статуса
/add_account - добавить Telegram аккаунт для комментирования
/new_task - создать новую задачу комментирования
/status - проверить статус активного аккаунта
/help - эта справка

💡 Как использовать:
1. Добавьте свой Telegram аккаунт командой /add_account
2. Создайте задачу командой /new_task
3. Выберите каналы для комментирования
4. Нажмите "Начать комментирование"
5. Бот автоматически сгенерирует и отправит комментарии

⚠️ Ограничения MVP:
- Только один активный аккаунт
- Только ручной запуск задач
- Комментируются последние 5 постов из каждого канала"""

    await message.answer(help_text)


async def start_bot():
    database.init_database()
    logger.info("🤖 Бот запущен")
    await dp.start_polling(bot)


def run():
    asyncio.run(start_bot())
