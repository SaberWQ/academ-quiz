from django.contrib.auth.models import AbstractUser

from django.db import models

class CustomUser(AbstractUser):
    """
    Розширена модель користувача з ролями для системи академічної доброчесності
    """
    ROLE_CHOICES = [
        ('student', 'Студент'),
        ('teacher', 'Викладач'),
        ('admin', 'Адміністратор'),
    ]
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='student',
        verbose_name='Роль'
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        verbose_name='Аватар'
    )
    bio = models.TextField(
        blank=True,
        verbose_name='Біографія'
    )
    total_tests_passed = models.IntegerField(
        default=0,
        verbose_name='Всього пройдено тестів'
    )
    average_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        verbose_name='Середній бал'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата реєстрації'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата оновлення'
    )
    
    class Meta:
        verbose_name = 'Користувач'
        verbose_name_plural = 'Користувачі'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    def is_teacher(self):
        """Перевірка чи користувач викладач"""
        return self.role == 'teacher'
    
    def is_admin(self):
        """Перевірка чи користувач адміністратор"""
        return self.role == 'admin'
    
    def update_statistics(self):
        """Оновити статистику користувача"""
        from tests.models import UserTestResult
        results = UserTestResult.objects.filter(user=self, completed=True)
        self.total_tests_passed = results.count()
        if self.total_tests_passed > 0:
            total_score = sum(r.score_percentage for r in results)
            self.average_score = total_score / self.total_tests_passed
        self.save()
