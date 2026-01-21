import datetime
import json
from peewee import *
from config import DATABASE_PATH

db = SqliteDatabase(DATABASE_PATH)


class BaseModel(Model):
    class Meta:
        database = db


class Account(BaseModel):
    id = AutoField()
    user_id = BigIntegerField()
    phone = CharField()
    session_data = TextField()
    is_active = BooleanField(default=True)
    created_at = DateTimeField(default=datetime.datetime.now)

    class Meta:
        table_name = 'accounts'


class Task(BaseModel):
    id = AutoField()
    user_id = BigIntegerField()
    type = CharField(default='commenting')
    status = CharField(default='pending')
    account_id = ForeignKeyField(Account, backref='tasks')
    selected_channels = TextField()
    created_at = DateTimeField(default=datetime.datetime.now)

    class Meta:
        table_name = 'tasks'

    def get_channels(self):
        try:
            return json.loads(self.selected_channels)
        except:
            return []

    def set_channels(self, channels):
        self.selected_channels = json.dumps(channels)


class CommentLog(BaseModel):
    id = AutoField()
    task_id = ForeignKeyField(Task, backref='comments')
    channel_id = BigIntegerField()
    post_id = IntegerField()
    comment_text = TextField()
    status = CharField()
    error_message = TextField(null=True)
    sent_at = DateTimeField(default=datetime.datetime.now)

    class Meta:
        table_name = 'comments_log'


def init_database():
    db.connect()
    db.create_tables([Account, Task, CommentLog])
    print("✅ База данных инициализирована")


def get_active_account(user_id: int):
    try:
        return Account.get((Account.user_id == user_id) & (Account.is_active == True))
    except DoesNotExist:
        return None


def create_account(user_id: int, phone: str, session_data: str):
    Account.update(is_active=False).where(Account.user_id == user_id).execute()
    account = Account.create(
        user_id=user_id,
        phone=phone,
        session_data=session_data,
        is_active=True
    )
    return account


def create_task(user_id: int, account_id: int, task_type: str = 'commenting'):
    task = Task.create(
        user_id=user_id,
        type=task_type,
        status='created',
        account_id=account_id,
        selected_channels='[]'
    )
    return task


def log_comment(task_id: int, channel_id: int, post_id: int, comment_text: str, status: str, error_message: str = None):
    log = CommentLog.create(
        task_id=task_id,
        channel_id=channel_id,
        post_id=post_id,
        comment_text=comment_text,
        status=status,
        error_message=error_message
    )
    return log


def get_task_stats(task_id: int):
    total = CommentLog.select().where(CommentLog.task_id == task_id).count()
    success = CommentLog.select().where((CommentLog.task_id == task_id) & (CommentLog.status == 'success')).count()
    failed = CommentLog.select().where((CommentLog.task_id == task_id) & (CommentLog.status == 'error')).count()
    
    return {
        'total': total,
        'success': success,
        'failed': failed
    }
