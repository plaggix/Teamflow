from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from .models import User, Project, Task, Comment, Attachment, Notification
from .forms import UserForm, ProjectForm, TaskForm, CommentForm
from django.http import JsonResponse
from django.db.models import Count
import json

def register(request):
    if request.method == 'POST':
        form = UserForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            Notification.objects.create(user=user, message=f"Bienvenue sur TeamFlow, {user.username} !")
            messages.success(request, "Inscription réussie !")
            return redirect('dashboard')
    else:
        form = UserForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Connexion réussie !")
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

@login_required
def dashboard(request):
    projects = request.user.projects.all()
    tasks = request.user.tasks.all()
    notifications = request.user.notifications.filter(read=False)
    task_stats = tasks.values('status').annotate(count=Count('status'))
    return render(request, 'dashboard.html', {
        'projects': projects,
        'tasks': tasks,
        'notifications': notifications,
        'task_stats': task_stats,
    })

@login_required
def project_list(request):
    projects = request.user.projects.all()
    return render(request, 'project_list.html', {'projects': projects})

@login_required
def project_detail(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            Notification.objects.create(
                user=request.user,
                message=f"Le projet {project.name} a été mis à jour."
            )
            messages.success(request, "Projet mis à jour !")
            return redirect('project_detail', project_id=project.id)
    else:
        form = ProjectForm(instance=project)
    return render(request, 'project_detail.html', {'project': project, 'form': form})

@login_required
def task_detail(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if request.method == 'POST':
        if 'comment' in request.POST:
            comment_form = CommentForm(request.POST)
            if comment_form.is_valid():
                comment = comment_form.save(commit=False)
                comment.task = task
                comment.user = request.user
                comment.save()
                Notification.objects.create(
                    user=request.user,
                    message=f"Nouveau commentaire sur la tâche {task.title}."
                )
                messages.success(request, "Commentaire ajouté !")
                return redirect('task_detail', task_id=task.id)
        else:
            form = TaskForm(request.POST, request.FILES, instance=task)
            if form.is_valid():
                form.save()
                Notification.objects.create(
                    user=request.user,
                    message=f"La tâche {task.title} a été mise à jour."
                )
                messages.success(request, "Tâche mise à jour !")
                return redirect('task_detail', task_id=task.id)
    else:
        form = TaskForm(instance=task)
        comment_form = CommentForm()
    return render(request, 'task_detail.html', {
        'task': task,
        'form': form,
        'comment_form': comment_form,
    })

@login_required
def kanban(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    tasks = project.tasks.all()
    return render(request, 'kanban.html', {'project': project, 'tasks': tasks})

@login_required
def list_view(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    tasks = project.tasks.all()
    return render(request, 'list_view.html', {'project': project, 'tasks': tasks})

@login_required
def calendar(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    tasks = project.tasks.all()
    return render(request, 'calendar.html', {'project': project, 'tasks': tasks})

@login_required
def update_task_status(request, task_id):
    if request.method == 'POST':
        data = json.loads(request.body)
        status = data.get('status')
        task = get_object_or_404(Task, id=task_id)
        task.status = status
        task.save()
        Notification.objects.create(
            user=request.user,
            message=f"Le statut de la tâche {task.title} a été mis à jour à {status}."
        )
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)