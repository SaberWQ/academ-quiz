from django.contrib import admin
from .models import Test, Question, Answer, UserTestResult, UserAnswer


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1
    fields = ['question_text', 'question_type', 'round_number', 'order_in_round', 'points']

class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 4
    fields = ['answer_text', 'is_correct', 'order']

@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ['title', 'test_code', 'author', 'difficulty', 'is_ai_generated', 'is_active', 'created_at']
    list_filter = ['difficulty', 'is_ai_generated', 'is_active', 'created_at']
    search_fields = ['title', 'test_code', 'description']
    readonly_fields = ['test_code', 'created_at', 'updated_at']
    inlines = [QuestionInline]
    
    fieldsets = (
        ('Основна інформація', {
            'fields': ('author', 'title', 'description', 'test_code')
        }),
        ('Налаштування', {
            'fields': ('difficulty', 'is_active', 'time_limit_minutes')
        }),
        ('ШІ-генерація', {
            'fields': ('is_ai_generated', 'ai_generation_prompt'),
            'classes': ('collapse',)
        }),
        ('Метадані', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['question_text_short', 'test', 'round_number', 'order_in_round', 'question_type', 'points']
    list_filter = ['question_type', 'round_number', 'test']
    search_fields = ['question_text']
    inlines = [AnswerInline]
    
    def question_text_short(self, obj):
        return obj.question_text[:50] + '...' if len(obj.question_text) > 50 else obj.question_text
    question_text_short.short_description = 'Питання'

@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ['answer_text_short', 'question', 'is_correct', 'order']
    list_filter = ['is_correct']
    search_fields = ['answer_text']
    
    def answer_text_short(self, obj):
        return obj.answer_text[:50] + '...' if len(obj.answer_text) > 50 else obj.answer_text
    answer_text_short.short_description = 'Відповідь'

@admin.register(UserTestResult)
class UserTestResultAdmin(admin.ModelAdmin):
    list_display = ['user', 'test', 'score', 'score_percentage', 'completed', 'started_at']
    list_filter = ['completed', 'started_at', 'test']
    search_fields = ['user__username', 'test__title']
    readonly_fields = ['started_at', 'completed_at', 'score_percentage']
    
    fieldsets = (
        ('Інформація', {
            'fields': ('user', 'test', 'room')
        }),
        ('Результати', {
            'fields': ('score', 'max_score', 'score_percentage', 'current_round')
        }),
        ('Час', {
            'fields': ('started_at', 'completed_at', 'completed', 'time_spent_seconds')
        }),
    )

@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = ['result', 'question_short', 'is_correct', 'answered_at']
    list_filter = ['is_correct', 'answered_at']
    search_fields = ['result__user__username', 'question__question_text']
    readonly_fields = ['answered_at']
    
    def question_short(self, obj):
        return obj.question.question_text[:50] + '...' if len(obj.question.question_text) > 50 else obj.question.question_text
    question_short.short_description = 'Питання'
