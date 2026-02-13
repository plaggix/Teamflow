from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import ensure_csrf_cookie
from django.http import JsonResponse
from google.cloud import firestore
from django.conf import settings
from django.shortcuts import redirect
from functools import wraps
import json

def firebase_login_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        # On vérifie si l'UID existe (injecté par ton middleware)
        if not getattr(request, 'user_uid', None):
            return redirect('users:login') # Redirige vers ta page de login
        return view_func(request, *args, **kwargs)
    return _wrapped_view


# Note : on n'importe plus csrf_exempt car on utilise le token dans le JS
db = settings.FIRESTORE_DB

def welcome(request):
    return render(request, 'welcome.html') 

def home(request):
    return render(request, 'home.html')

@ensure_csrf_cookie

def dashboard(request):
    return render(request, 'tasks/dashboard.html')


def create_project_api(request):
    user_uid = getattr(request, 'user_uid', None)
    if not user_uid:
        return JsonResponse({'error': 'Non autorisé'}, status=401)

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            name = data.get('name')
            if not name:
                return JsonResponse({'error': 'Nom du projet requis'}, status=400)
            
            project_data = {
                'name': name,
                'owner': user_uid,
                'members': [user_uid],
                'progress': 0,
                'created_at': firestore.SERVER_TIMESTAMP
            }
            db.collection('projects').add(project_data)
            return JsonResponse({'status': 'Projet ajouté'})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
            
    return JsonResponse({'error': 'Mauvaise méthode'}, status=405)


def get_projects_api(request):
    # On vérifie l'UID injecté par le middleware
    user_uid = getattr(request, 'user_uid', None)
    
    if not user_uid:
        # On renvoie une erreur JSON propre (401), pas de redirection HTML !
        return JsonResponse({'error': 'Veuillez vous connecter'}, status=401)

    try:
        projects_query = db.collection('projects').where('owner', '==', user_uid).stream()
        projects_list = []
        for p in projects_query:
            data = p.to_dict()
            projects_list.append({
                'id': p.id,
                'name': data.get('name', 'Sans nom'),
                'progress': data.get('progress', 0)
            })
        return JsonResponse({'projects': projects_list})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
    

def delete_project_api(request, project_id):
    if request.method == 'POST':
        db.collection('projects').document(project_id).delete()
        return JsonResponse({'status': 'Projet supprimé'})
    return JsonResponse({'error': 'Mauvaise méthode'}, status=405)

@firebase_login_required
def project_detail(request, project_id):
    return render(request, 'tasks/project_detail.html', {'project_id': project_id})

@firebase_login_required
def get_project_data_api(request, project_id):
    project_ref = db.collection('projects').document(project_id)
    project = project_ref.get().to_dict()
    
    user_uid = getattr(request, 'user_uid', None)
    if not project or user_uid not in project.get('members', []):
        return JsonResponse({'error': 'Accès interdit'}, status=403)
    
    tasks = []
    task_docs = project_ref.collection('tasks').stream()
    for doc in task_docs:
        t = doc.to_dict()
        t['id'] = doc.id
        tasks.append(t)
    
    return JsonResponse({
        'project': project,
        'tasks': tasks
    })

@firebase_login_required
def create_task_api(request, project_id):
    if request.method == 'POST':
        data = json.loads(request.body)
        title = data.get('title')
        if not title:
            return JsonResponse({'error': 'Titre requis'}, status=400)
        db.collection('projects').document(project_id).collection('tasks').add({
            'title': title,
            'description': data.get('description', ''),
            'status': 'TODO',
            'assigned_to': data.get('assigned_to', ''),
            'created_at': firestore.SERVER_TIMESTAMP
        })
        return JsonResponse({'status': 'Tâche créée'})
    return JsonResponse({'error': 'Mauvaise méthode'}, status=405)

@firebase_login_required
def update_task_api(request, project_id, task_id):
    if request.method == 'POST':
        data = json.loads(request.body)
        db.collection('projects').document(project_id).collection('tasks').document(task_id).update(data)
        return JsonResponse({'status': 'Tâche mise à jour'})
    return JsonResponse({'error': 'Mauvaise méthode'}, status=405)

@firebase_login_required
def delete_task_api(request, project_id, task_id):
    if request.method == 'POST':
        db.collection('projects').document(project_id).collection('tasks').document(task_id).delete()
        return JsonResponse({'status': 'Tâche supprimée'})
    return JsonResponse({'error': 'Mauvaise méthode'}, status=405)

@firebase_login_required
def add_member_api(request, project_id):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            username = data.get('username')
            if not username:
                return JsonResponse({'error': 'Nom d’utilisateur requis'}, status=400)

            # --- NOUVEAU : Vérifier si l'utilisateur existe dans Firestore ---
            # On suppose que tu as une collection 'users' où le champ 'username' est stocké
            user_exists = db.collection('users').where('username', '==', username).limit(1).get()

            if not user_exists:
                return JsonResponse({'error': f"L'utilisateur '{username}' n'existe pas."}, status=404)

            # Si il existe, on récupère son UID (optionnel, selon ta logique de membres)
            # user_data = user_exists[0].to_dict()
            
            project_ref = db.collection('projects').document(project_id)
            project_ref.update({
                'members': firestore.ArrayUnion([username]) # Ou l'UID si tu préfères
            })
            return JsonResponse({'status': f'Membre {username} ajouté'})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
            
    return JsonResponse({'error': 'Mauvaise méthode'}, status=405)

@firebase_login_required
def get_user_stats_api(request):
    user_uid = getattr(request, 'user_uid', None)
    
    try:
        # 1. Compter les projets dont l'utilisateur est membre
        projects_query = db.collection('projects').where('members', 'array_contains', user_uid).stream()
        projects_list = list(projects_query)
        active_projects_count = len(projects_list)

        # 2. Compter toutes les tâches "TODO" dans tous ces projets
        todo_tasks_count = 0
        for p_doc in projects_list:
            tasks_todo = p_doc.reference.collection('tasks').where('status', '==', 'TODO').get()
            todo_tasks_count += len(tasks_todo)

        return JsonResponse({
            'active_projects': active_projects_count,
            'todo_tasks': todo_tasks_count,
            'status': 'Live'
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)