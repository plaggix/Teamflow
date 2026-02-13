from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('', views.welcome, name='welcome'),
    path('home/', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('create/', views.create_user),
    path('list/', views.read_users),
    path('update/<str:user_id>/', views.update_user),
    path('delete/<str:user_id>/', views.delete_user),
    path('post_firebase_user/', views.post_firebase_user, name='post_firebase_user'),
]
