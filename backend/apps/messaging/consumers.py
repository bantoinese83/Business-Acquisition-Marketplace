import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth import get_user_model

User = get_user_model()


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        if not self.user.is_authenticated:
            await self.close()
            return

        self.conversation_id = self.scope["url_route"]["kwargs"]["conversation_id"]
        self.room_group_name = f"chat_{self.conversation_id}"

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)

        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get("type")

        if message_type == "message":
            message_content = data.get("message")
            conversation_id = data.get("conversation_id")

            if conversation_id and message_content:
                message = await self.save_message(conversation_id, message_content)

                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        "type": "chat_message",
                        "message": {
                            "id": message["id"],
                            "sender": message["sender"],
                            "content": message["content"],
                            "created_at": message["created_at"],
                        },
                    },
                )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({"type": "message", "message": event["message"]}))

    @database_sync_to_async
    def save_message(self, conversation_id, content):
        from .models import Conversation, Message

        try:
            conversation = Conversation.objects.get(id=conversation_id)
            if self.user not in conversation.participants.all():
                return None

            message = Message.objects.create(
                conversation=conversation, sender=self.user, content=content
            )

            conversation.updated_at = message.created_at
            conversation.save(update_fields=["updated_at"])

            return {
                "id": message.id,
                "sender": {
                    "id": self.user.id,
                    "email": self.user.email,
                    "name": f"{self.user.first_name} {self.user.last_name}".strip()
                    or self.user.username,
                },
                "content": message.content,
                "created_at": message.created_at.isoformat(),
            }
        except Conversation.DoesNotExist:
            return None
