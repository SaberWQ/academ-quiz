from django.urls import path
from . import views

app_name = 'rooms'

urlpatterns = [
    # Room management
    path('', views.room_list, name='room_list'),
    path('create/', views.room_create, name='room_create'),
    path('<str:room_code>/', views.room_detail, name='room_detail'),
    path('<str:room_code>/join/', views.room_join, name='room_join'),
    path('<str:room_code>/leave/', views.room_leave, name='room_leave'),
    path('<str:room_code>/start/', views.room_start, name='room_start'),
    path('<str:room_code>/end/', views.room_end, name='room_end'),
    
    # Room quiz
    path('<str:room_code>/quiz/', views.room_quiz, name='room_quiz'),
    path('<str:room_code>/quiz/question/<int:question_id>/', views.room_quiz_question, name='room_quiz_question'),
    path('<str:room_code>/results/', views.room_results, name='room_results'),
]
