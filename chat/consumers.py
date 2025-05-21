import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import User

from chat.models import Group, Message


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.group_id = self.scope["url_route"]["kwargs"]["group_id"]
        self.room_group_name = f"chat_{self.group_id}"

        # Join room group
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)

        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data["message"]
        user_id = data["user_id"]
        tagged_user_ids = data.get("tagged_users", [])

        message_obj = await self.save_message(user_id, message, tagged_user_ids, False)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": message,
                "user_id": user_id,
                "username": self.scope["user"].username,
                "message_id": message_obj.id,
                "tagged_users": tagged_user_ids,
                "is_abusive": False,
                "created_at": message_obj.created_at.isoformat(),
            },
        )

    async def chat_message(self, event):
        await self.send(
            text_data=json.dumps(
                {
                    "message": event["message"],
                    "user_id": event["user_id"],
                    "username": event["username"],
                    "message_id": event["message_id"],
                    "tagged_users": event["tagged_users"],
                    "is_abusive": event["is_abusive"],
                    "created_at": event["created_at"],
                }
            )
        )

    @database_sync_to_async
    def save_message(self, user_id, content, tagged_user_ids, is_abusive=False):
        user = User.objects.get(id=user_id)
        group = Group.objects.get(id=self.group_id)

        message = Message.objects.create(
            group=group, user=user, content=content, is_abusive=is_abusive
        )

        # Add tagged users
        for user_id in tagged_user_ids:
            try:
                tagged_user = User.objects.get(id=user_id)
                message.tagged_users.add(tagged_user)
            except User.DoesNotExist:
                pass

        return message
