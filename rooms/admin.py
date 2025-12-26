from django.contrib import admin
from .models import Room, RoomParticipant, ChatMessage


class RoomParticipantInline(admin.TabularInline):
    model = RoomParticipant
    extra = 0
    fields = ['user', 'joined_at', 'is_active', 'is_ready']
    readonly_fields = ['joined_at']

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'room_code', 'host', 'test', 'status', 'get_participants_count', 'created_at']
    list_filter = ['status', 'is_public', 'created_at']
    search_fields = ['name', 'room_code', 'host__username']
    readonly_fields = ['room_code', 'created_at', 'started_at', 'ended_at']
    inlines = [RoomParticipantInline]
    
    fieldsets = (
        ('Основна інформація', {
            'fields': ('host', 'test', 'name', 'description', 'room_code')
        }),
        ('Налаштування', {
            'fields': ('status', 'current_round', 'max_participants', 'is_public', 'password')
        }),
        ('Час', {
            'fields': ('created_at', 'started_at', 'ended_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(RoomParticipant)
class RoomParticipantAdmin(admin.ModelAdmin):
    list_display = ['user', 'room', 'joined_at', 'is_active', 'is_ready']
    list_filter = ['is_active', 'is_ready', 'joined_at']
    search_fields = ['user__username', 'room__name']
    readonly_fields = ['joined_at', 'left_at']

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['user', 'room', 'message_short', 'timestamp']
    list_filter = ['timestamp', 'room']
    search_fields = ['user__username', 'message']
    readonly_fields = ['timestamp']
    
    def message_short(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_short.short_description = 'Повідомлення'
