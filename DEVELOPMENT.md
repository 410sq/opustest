# Development Guide

## Architecture Overview

### Components

1. **telegram_bot.py** - Bot Interface Layer
   - Handles Telegram Bot API via Aiogram 3
   - Manages user interactions (commands, callbacks)
   - FSM (Finite State Machine) for conversation flows
   - Inline keyboards for channel selection

2. **user_account.py** - User Bot Layer
   - Manages Telegram user accounts via Telethon
   - Session creation and management
   - Channel operations (get dialogs, join, get posts, send comments)
   - Task processing logic

3. **vsegpt_client.py** - AI Integration
   - VsGPT API client for comment generation
   - Error handling and fallbacks
   - Prompt templating

4. **database.py** - Data Layer
   - Peewee ORM models
   - Database initialization
   - Helper functions for CRUD operations

5. **config.py** - Configuration
   - Environment variable loading
   - Constants and settings
   - Comment generation prompt

6. **main.py** - Application Entry Point
   - Logger setup
   - Directory creation
   - Bot startup

## State Machine Flow

### Add Account Flow
```
/add_account
  ↓
[waiting_for_phone] → User sends phone
  ↓
[waiting_for_code] → User sends code
  ↓
Session created → Account saved → [clear state]
```

### Create Task Flow
```
/new_task
  ↓
Select "Комментирование"
  ↓
[selecting_channels] → Load channels → Show inline keyboard
  ↓
User toggles channels → Update keyboard
  ↓
User clicks "Начать" → Process task → [clear state]
```

## Database Schema

```sql
-- accounts table
CREATE TABLE accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id BIGINT NOT NULL,
    phone VARCHAR NOT NULL,
    session_data TEXT NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- tasks table
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id BIGINT NOT NULL,
    type VARCHAR DEFAULT 'commenting',
    status VARCHAR DEFAULT 'pending',
    account_id INTEGER REFERENCES accounts(id),
    selected_channels TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- comments_log table
CREATE TABLE comments_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER REFERENCES tasks(id),
    channel_id BIGINT NOT NULL,
    post_id INTEGER NOT NULL,
    comment_text TEXT NOT NULL,
    status VARCHAR NOT NULL,
    error_message TEXT,
    sent_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## Adding New Features

### Adding a New Command

1. Add command handler to `telegram_bot.py`:

```python
@router.message(Command('mycommand'))
async def cmd_mycommand(message: Message):
    await message.answer("Command response")
```

2. Update help text in `/help` command

### Adding a New Task Type

1. Update `database.py`:
   - No changes needed (type is flexible)

2. Add button in `telegram_bot.py` → `cmd_new_task`:
```python
[InlineKeyboardButton(text="🔔 New Task Type", callback_data="task_newtype")]
```

3. Add callback handler:
```python
@router.callback_query(F.data == "task_newtype")
async def task_newtype(callback: CallbackQuery, state: FSMContext):
    # Implementation
    pass
```

4. Implement processing logic in `user_account.py`

### Adding New Database Model

1. Define model in `database.py`:
```python
class NewModel(BaseModel):
    id = AutoField()
    field1 = CharField()
    field2 = IntegerField()
    
    class Meta:
        table_name = 'new_model'
```

2. Add to `init_database()`:
```python
db.create_tables([Account, Task, CommentLog, NewModel])
```

## Testing

### Manual Testing Checklist

- [ ] `/start` - Shows welcome message
- [ ] `/add_account` - Phone input flow works
- [ ] Code input - Session creation successful
- [ ] `/status` - Shows account info
- [ ] `/new_task` - Shows task types
- [ ] Channel selection - Toggles work correctly
- [ ] Start commenting - Task processes successfully
- [ ] Comments appear in channels
- [ ] Database logs created
- [ ] Error handling works (invalid phone, wrong code, etc.)

### Testing with Mock API

Create `.env.test`:
```env
BOT_TOKEN=test_token
API_ID=12345
API_HASH=test_hash
VSGPT_API_KEY=test_key
DATABASE_PATH=test_database.db
```

## Common Development Tasks

### View Database

```bash
sqlite3 bot_database.db
```

```sql
-- View all accounts
SELECT * FROM accounts;

-- View all tasks
SELECT * FROM tasks;

-- View comment logs for a task
SELECT * FROM comments_log WHERE task_id = 1;

-- Task statistics
SELECT status, COUNT(*) FROM comments_log GROUP BY status;
```

### Clear Database

```bash
rm bot_database.db
python main.py  # Will recreate tables
```

### Debug Logging

Add to `main.py`:
```python
logging.basicConfig(
    level=logging.DEBUG,  # Changed from INFO to DEBUG
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Test VsGPT API

```python
import asyncio
from vsegpt_client import VsGPTClient

async def test():
    client = VsGPTClient()
    comment = await client.generate_comment("Test post about Python")
    print(f"Generated: {comment}")

asyncio.run(test())
```

## Error Handling Patterns

### Bot Handler Errors

```python
@router.message(Command('example'))
async def cmd_example(message: Message):
    try:
        # Your code
        pass
    except Exception as e:
        logger.error(f"Error in cmd_example: {e}", exc_info=True)
        await message.answer("❌ Произошла ошибка. Попробуйте позже.")
```

### Telethon Errors

```python
from telethon.errors import FloodWaitError, ChatAdminRequiredError

try:
    await client.send_message(channel_id, text)
except FloodWaitError as e:
    logger.error(f"FloodWait: {e.seconds} seconds")
    await asyncio.sleep(e.seconds)
except ChatAdminRequiredError:
    logger.error("No permission to send messages")
```

## Performance Considerations

### Batch Operations

For multiple channels:
```python
# Good: Process sequentially with delays
for channel in channels:
    await process_channel(channel)
    await asyncio.sleep(random.uniform(1, 3))

# Bad: Process all at once (may trigger flood protection)
await asyncio.gather(*[process_channel(ch) for ch in channels])
```

### Database Optimization

```python
# Good: Single query
accounts = Account.select().where(Account.is_active == True)

# Bad: Multiple queries in loop
for user_id in user_ids:
    account = Account.get(Account.user_id == user_id)
```

## Security Best Practices

1. **Never commit secrets**
   - Use `.env` for all sensitive data
   - Keep `.env` in `.gitignore`

2. **Validate user input**
   ```python
   if not phone.startswith('+'):
       await message.answer("Invalid phone format")
       return
   ```

3. **Sanitize database queries**
   - Peewee handles this automatically
   - Never use raw SQL with user input

4. **Rate limiting**
   - Built-in via delays
   - Monitor FloodWaitError occurrences

## Deployment

### Local Deployment

```bash
# Install dependencies
pip install -r requirements.txt

# Configure .env
cp .env.example .env
# Edit .env with your values

# Run
python main.py
```

### Production Deployment

1. **Use systemd service** (Linux):

```ini
# /etc/systemd/system/telegram-bot.service
[Unit]
Description=Telegram Traffer Bot
After=network.target

[Service]
Type=simple
User=botuser
WorkingDirectory=/opt/telegram-bot
Environment="PYTHONUNBUFFERED=1"
ExecStart=/opt/telegram-bot/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
sudo systemctl status telegram-bot
```

2. **Docker** (Future enhancement):

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

### Monitoring

Check logs:
```bash
tail -f bot.log
```

Check process:
```bash
ps aux | grep python
```

Database backup:
```bash
cp bot_database.db bot_database.db.backup
```

## Troubleshooting

### Bot Not Responding

1. Check if process is running
2. Check bot token is valid
3. Check network connectivity
4. Review logs for errors

### Session Errors

1. Delete session files: `rm sessions/*`
2. Re-add account via `/add_account`
3. Check API_ID and API_HASH are correct

### Database Locked

1. Close all connections
2. Restart bot
3. If persists, copy database and restart fresh

## Future Enhancements

- [ ] Multi-account support
- [ ] Scheduled tasks (cron-like)
- [ ] Comment history tracking (avoid duplicates)
- [ ] Web dashboard
- [ ] Proxy support
- [ ] Analytics and reporting
- [ ] Task templates
- [ ] Channel blacklist/whitelist
- [ ] Custom comment styles per channel
- [ ] Post filtering (by keywords, date, etc.)
