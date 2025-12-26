from django.db import models
from django.contrib.auth import get_user_model
import random
import string

User = get_user_model()


class Test(models.Model):
    """
    Модель тесту з 4 раунди по 12 питань
    """
    DIFFICULTY_CHOICES = [
        ('easy', 'Легкий'),
        ('medium', 'Середній'),
        ('hard', 'Складний'),
    ]
    
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_tests',
        verbose_name='Автор'
    )
    title = models.CharField(
        max_length=200,
        verbose_name='Назва тесту'
    )
    description = models.TextField(
        verbose_name='Опис тесту'
    )
    test_code = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='Код тесту'
    )
    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default='medium',
        verbose_name='Складність'
    )
    is_ai_generated = models.BooleanField(
        default=False,
        verbose_name='Згенеровано ШІ'
    )
    ai_generation_prompt = models.TextField(
        blank=True,
        verbose_name='Промпт для генерації ШІ'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активний'
    )
    time_limit_minutes = models.IntegerField(
        default=60,
        verbose_name='Обмеження часу (хвилини)'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата створення'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата оновлення'
    )
    
    class Meta:
        verbose_name = 'Тест'
        verbose_name_plural = 'Тести'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} ({self.test_code})"
    
    def save(self, *args, **kwargs):
        if not self.test_code:
            self.test_code = self.generate_test_code()
        super().save(*args, **kwargs)
    
    @staticmethod
    def generate_test_code():
        """Генерація унікального коду тесту"""
        while True:
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            if not Test.objects.filter(test_code=code).exists():
                return code
    
    def get_total_questions(self):
        """Отримати загальну кількість питань"""
        return self.questions.count()
    
    def get_questions_by_round(self, round_number):
        """Отримати питання для конкретного раунду (12 питань)"""
        start_index = (round_number - 1) * 12
        end_index = round_number * 12
        return self.questions.all()[start_index:end_index]


class Question(models.Model):
    """
    Модель питання тесту
    """
    test = models.ForeignKey(
        Test,
        on_delete=models.CASCADE,
        related_name='questions',
        verbose_name='Тест'
    )
    question_text = models.TextField(
        verbose_name='Текст питання'
    )
    question_type = models.CharField(
        max_length=20,
        choices=[
            ('single', 'Одна правильна відповідь'),
            ('multiple', 'Кілька правильних відповідей'),
        ],
        default='single',
        verbose_name='Тип питання'
    )
    round_number = models.IntegerField(
        default=1,
        verbose_name='Номер раунду (1-4)'
    )
    order_in_round = models.IntegerField(
        default=1,
        verbose_name='Порядок в раунді (1-12)'
    )
    points = models.IntegerField(
        default=1,
        verbose_name='Кількість балів'
    )
    explanation = models.TextField(
        blank=True,
        verbose_name='Пояснення'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата створення'
    )
    
    class Meta:
        verbose_name = 'Питання'
        verbose_name_plural = 'Питання'
        ordering = ['test', 'round_number', 'order_in_round']
        unique_together = ['test', 'round_number', 'order_in_round']
    
    def __str__(self):
        return f"Раунд {self.round_number}, Питання {self.order_in_round}: {self.question_text[:50]}"
    
    def get_correct_answers(self):
        """Отримати правильні відповіді"""
        return self.answers.filter(is_correct=True)


class Answer(models.Model):
    """
    Модель варіанту відповіді на питання
    """
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='answers',
        verbose_name='Питання'
    )
    answer_text = models.TextField(
        verbose_name='Текст відповіді'
    )
    is_correct = models.BooleanField(
        default=False,
        verbose_name='Правильна відповідь'
    )
    order = models.IntegerField(
        default=1,
        verbose_name='Порядок відображення'
    )
    
    class Meta:
        verbose_name = 'Відповідь'
        verbose_name_plural = 'Відповіді'
        ordering = ['question', 'order']
    
    def __str__(self):
        status = "✓" if self.is_correct else "✗"
        return f"{status} {self.answer_text[:30]}"


class UserTestResult(models.Model):
    """
    Модель результатів проходження тесту користувачем
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='test_results',
        verbose_name='Користувач'
    )
    test = models.ForeignKey(
        Test,
        on_delete=models.CASCADE,
        related_name='results',
        verbose_name='Тест'
    )
    room = models.ForeignKey(
        'rooms.Room',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='test_results',
        verbose_name='Кімната'
    )
    started_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Час початку'
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Час завершення'
    )
    completed = models.BooleanField(
        default=False,
        verbose_name='Завершено'
    )
    current_round = models.IntegerField(
        default=1,
        verbose_name='Поточний раунд'
    )
    score = models.IntegerField(
        default=0,
        verbose_name='Набрано балів'
    )
    max_score = models.IntegerField(
        default=48,
        verbose_name='Максимальна кількість балів'
    )
    score_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        verbose_name='Відсоток правильних відповідей'
    )
    time_spent_seconds = models.IntegerField(
        default=0,
        verbose_name='Витрачено часу (секунди)'
    )
    
    class Meta:
        verbose_name = 'Результат тесту'
        verbose_name_plural = 'Результати тестів'
        ordering = ['-started_at']
        unique_together = ['user', 'test', 'started_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.test.title} ({self.score}/{self.max_score})"
    
    def calculate_score_percentage(self):
        """Розрахувати відсоток правильних відповідей"""
        if self.max_score > 0:
            self.score_percentage = (self.score / self.max_score) * 100
        else:
            self.score_percentage = 0
        self.save()
    
    def mark_completed(self):
        """Позначити тест як завершений"""
        from django.utils import timezone
        self.completed = True
        self.completed_at = timezone.now()
        self.calculate_score_percentage()
        self.save()
        
        # Оновити статистику користувача
        self.user.update_statistics()


class UserAnswer(models.Model):
    """
    Модель збереження відповідей користувача
    """
    result = models.ForeignKey(
        UserTestResult,
        on_delete=models.CASCADE,
        related_name='user_answers',
        verbose_name='Результат'
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        verbose_name='Питання'
    )
    selected_answers = models.ManyToManyField(
        Answer,
        verbose_name='Вибрані відповіді'
    )
    is_correct = models.BooleanField(
        default=False,
        verbose_name='Правильно'
    )
    answered_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Час відповіді'
    )
    
    class Meta:
        verbose_name = 'Відповідь користувача'
        verbose_name_plural = 'Відповіді користувачів'
        ordering = ['answered_at']
        unique_together = ['result', 'question']
    
    def __str__(self):
        status = "✓" if self.is_correct else "✗"
        return f"{status} {self.result.user.username} - {self.question.question_text[:30]}"
    
    def check_correctness(self):
        """Перевірити правильність відповіді"""
        correct_answers = set(self.question.get_correct_answers())
        selected_answers = set(self.selected_answers.all())
        self.is_correct = (correct_answers == selected_answers)
        self.save()
        return self.is_correct
