from mongoengine import Document, StringField, ReferenceField, FloatField, ListField, DateTimeField
from django.contrib.auth.hashers import make_password, check_password
import uuid
from datetime import datetime

class User(Document):
    username = StringField(required=True, unique=True)
    email = StringField(required=True, unique=True)
    password = StringField(required=True)

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    meta = {'collection': 'users'}

class Resume(Document):
    resumeId = StringField(required=True, unique=True, default=lambda: str(uuid.uuid4()))
    user = ReferenceField(User, required=True)
    atsScore = FloatField(required=True, min_value=0, max_value=100)

    meta = {'collection': 'resumes'}

class Chat(Document):
    user = ReferenceField(User, required=True)
    messages = ListField()  # Each message can be a dict like {"role": "user/ai", "content": "..."}
    created_at = DateTimeField(default=datetime.utcnow)

    meta = {'collection': 'chats'}