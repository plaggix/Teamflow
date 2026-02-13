from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Project, Task, Comment

class UserForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'avatar', 'password1', 'password2']

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'description', 'members']

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'priority', 'due_date', 'assignees', 'status']

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']