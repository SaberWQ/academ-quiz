from django.db import models
from django.contrib.auth import get_user_model
import random
import string

User = get_user_model()


class Room(models.Model):
    """
    Модель кімнати для проходження тесту в реальному часі
    """
    STATUS_CHOICES = [
        ('waiting', 'Очікування'),
        ('in_progress', 'В процесі'),
        ('completed', 'Завершено'),
    ]
    
    host = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='hosted_rooms',
        verbose_name='Ведучий'
    )
    test = models.ForeignKey(
        'tests.Test',
        on_delete=models.CASCADE,
        related_name='rooms',
        verbose_name='Тест'
    )
    room_code = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='Код кімнати'
    )
    name = models.CharField(
        max_length=200,
        verbose_name='Назва кімнати'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Опис кімнати'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='waiting',
        verbose_name='Статус'
    )
    max_participants = models.IntegerField(
        default=50,
        verbose_name='Максимум учасників'
    )
    current_round = models.IntegerField(
        default=1,
        verbose_name='Поточний раунд'
    )
    is_public = models.BooleanField(
        default=True,
        verbose_name='Публічна кімната'
    )
    password = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Пароль'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата створення'
    )
    started_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Час початку'
    )
    ended_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Час завершення'
    )
    
    class Meta:
        verbose_name = 'Кімната'
        verbose_name_plural = 'Кімнати'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.room_code}) - {self.get_status_display()}"
    
    def save(self, *args, **kwargs):
        if not self.room_code:
            self.room_code = self.generate_room_code()
        super().save(*args, **kwargs)
    
    @staticmethod
    def generate_room_code():
        """Генерація унікального коду кімнати"""
        while True:
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
            if not Room.objects.filter(room_code=code).exists():
                return code
    
    def get_participants_count(self):
        """Отримати кількість учасників"""
        return self.participants.filter(is_active=True).count()
    
    def is_full(self):
        """Перевірити чи кімната заповнена"""
        return self.get_participants_count() >= self.max_participants
    
    def can_start(self):
        """Перевірити чи можна почати тест"""
        return self.status == 'waiting' and self.get_participants_count() > 0
    
    def start_test(self):
        """Почати тест в кімнаті"""
        from django.utils import timezone
        if self.can_start():
            self.status = 'in_progress'
            self.started_at = timezone.now()
            self.save()
            return True
        return False
    
    def end_test(self):
        """Завершити тест в кімнаті"""
        from django.utils import timezone
        self.status = 'completed'
        self.ended_at = timezone.now()
        self.save()


class RoomParticipant(models.Model):
    """
    Модель учасника кімнати
    """
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name='participants',
        verbose_name='Кімната'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='room_participations',
        verbose_name='Користувач'
    )
    joined_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Час приєднання'
    )
    left_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Час виходу'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активний'
    )
    is_ready = models.BooleanField(
        default=False,
        verbose_name='Готовий'
    )
    
    class Meta:
        verbose_name = 'Учасник кімнати'
        verbose_name_plural = 'Учасники кімнат'
        ordering = ['joined_at']
        unique_together = ['room', 'user']
    
    def __str__(self):
        status = "Активний" if self.is_active else "Неактивний"
        return f"{self.user.username} в {self.room.name} ({status})"
    
    def leave_room(self):
        """Покинути кімнату"""
        from django.utils import timezone
        self.is_active = False
        self.left_at = timezone.now()
        self.save()


class ChatMessage(models.Model):
    """
    Модель повідомлення в чаті кімнати
    """
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name='chat_messages',
        verbose_name='Кімната'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='chat_messages',
        verbose_name='Користувач'
    )
    message = models.TextField(
        verbose_name='Повідомлення'
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Час відправлення'
    )
    
    class Meta:
        verbose_name = 'Повідомлення чату'
        verbose_name_plural = 'Повідомлення чату'
        ordering = ['timestamp']
    
    def __str__(self):
        return f"{self.user.username}: {self.message[:30]}"
