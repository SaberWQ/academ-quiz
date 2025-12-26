import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model

User = get_user_model()

class RoomConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time room communication.
    Handles user joining, chat messages, quiz synchronization, and results.
    """
    
    async def connect(self):
        """Accept WebSocket connection and add user to room group"""
        self.room_code = self.scope['url_route']['kwargs']['room_code']
        self.room_group_name = f'room_{self.room_code}'
        self.user = self.scope['user']
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Notify room of new user
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'user_join',
                'username': self.user.username if self.user.is_authenticated else 'Анонім',
                'user_id': self.user.id if self.user.is_authenticated else None,
            }
        )
    
    async def disconnect(self, close_code):
        """Remove user from room group on disconnect"""
        # Notify room of user leaving
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'user_leave',
                'username': self.user.username if self.user.is_authenticated else 'Анонім',
            }
        )
        
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Receive message from WebSocket and broadcast to room"""
        data = json.loads(text_data)
        message_type = data.get('type', 'chat_message')
        
        if message_type == 'chat_message':
            # Broadcast chat message to room
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': data.get('message', ''),
                    'username': self.user.username if self.user.is_authenticated else 'Анонім',
                    'timestamp': data.get('timestamp', ''),
                }
            )
        elif message_type == 'quiz_start':
            # Broadcast quiz start to all participants
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'quiz_start',
                    'quiz_id': data.get('quiz_id'),
                    'round_number': data.get('round_number', 1),
                }
            )
        elif message_type == 'answer_submitted':
            # Broadcast answer submission (for real-time progress)
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'answer_submitted',
                    'username': self.user.username if self.user.is_authenticated else 'Анонім',
                    'question_number': data.get('question_number'),
                }
            )
    
    # Handler methods for group sends
    async def user_join(self, event):
        """Send user join notification to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'user_join',
            'username': event['username'],
            'user_id': event['user_id'],
        }))
    
    async def user_leave(self, event):
        """Send user leave notification to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'user_leave',
            'username': event['username'],
        }))
    
    async def chat_message(self, event):
        """Send chat message to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'chat_message',
            'message': event['message'],
            'username': event['username'],
            'timestamp': event['timestamp'],
        }))
    
    async def quiz_start(self, event):
        """Send quiz start notification to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'quiz_start',
            'quiz_id': event['quiz_id'],
            'round_number': event['round_number'],
        }))
    
    async def answer_submitted(self, event):
        """Send answer submission notification to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'answer_submitted',
            'username': event['username'],
            'question_number': event['question_number'],
        }))
