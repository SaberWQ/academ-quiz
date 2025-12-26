from django.urls import path
from . import views

app_name = 'tests'

urlpatterns = [
    # Landing page
    path('', views.home, name='home'),
    
    # Test management
    path('tests/', views.test_list, name='test_list'),
    path('tests/create/', views.test_create, name='test_create'),
    path('tests/<int:test_id>/', views.test_detail, name='test_detail'),
    path('tests/<int:test_id>/edit/', views.test_edit, name='test_edit'),
    path('tests/<int:test_id>/delete/', views.test_delete, name='test_delete'),
    
    # AI Generation
    path('tests/generate/', views.test_generate_ai, name='test_generate_ai'),
    
    # Test passing
    path('tests/<int:test_id>/start/', views.test_start, name='test_start'),
    path('tests/<int:test_id>/question/<int:question_id>/', views.test_question, name='test_question'),
    path('tests/<int:test_id>/submit/', views.test_submit, name='test_submit'),
    
    # Results
    path('results/', views.results_list, name='results_list'),
    path('results/<int:result_id>/', views.result_detail, name='result_detail'),
]
