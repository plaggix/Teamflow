from django.contrib import admin
from django.urls import path
from core import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('projects/', views.project_list, name='project_list'),
    path('project/<int:project_id>/', views.project_detail, name='project_detail'),
    path('task/<int:task_id>/', views.task_detail, name='task_detail'),
    path('task/<int:task_id>/update_status/', views.update_task_status, name='update_task_status'),
    path('project/<int:project_id>/kanban/', views.kanban, name='kanban'),
    path('project/<int:project_id>/list/', views.list_view, name='list_view'),
    path('project/<int:project_id>/calendar/', views.calendar, name='calendar'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)