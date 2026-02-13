from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('api/projects/', views.get_projects_api, name='get_projects_api'),
    path('api/projects/create/', views.create_project_api, name='create_project_api'),
    path('api/projects/<str:project_id>/delete/', views.delete_project_api, name='delete_project_api'),
    path('projects/<str:project_id>/', views.project_detail, name='project_detail'),
    path('api/projects/<str:project_id>/data/', views.get_project_data_api, name='get_project_data_api'),
    path('api/projects/<str:project_id>/tasks/create/', views.create_task_api, name='create_task_api'),
    path('api/projects/<str:project_id>/tasks/<str:task_id>/update/', views.update_task_api, name='update_task_api'),
    path('api/projects/<str:project_id>/tasks/<str:task_id>/delete/', views.delete_task_api, name='delete_task_api'),
    path('api/projects/<str:project_id>/members/add/', views.add_member_api, name='add_member_api'),
    path('api/user-stats/', views.get_user_stats_api, name='user_stats_api'),
]
