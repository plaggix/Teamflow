from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from .forms import CustomUserCreationForm, CustomAuthenticationForm
from django.http import JsonResponse
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.contrib.auth import logout as django_logout
from firebase_admin import auth as firebase_auth
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.middleware.csrf import get_token
from firebase_admin import auth
from config.settings import FIRESTORE_DB
import json

db = settings.FIRESTORE_DB




def user_login(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = CustomAuthenticationForm()
    return render(request, 'users/login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('login')


def register_user(request):
    if request.method == 'POST':
        data = {
            'username': request.POST.get('username'),
            'email': request.POST.get('email')
        }
        settings.FIRESTORE_DB.collection('users').add(data)
        return JsonResponse({'status': 'User registered'})
    return JsonResponse({'error': 'Invalid request'}, status=400)


@csrf_exempt
def create_user(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        doc_ref = db.collection('users').add(data)
        return JsonResponse({'status': 'User created', 'id': doc_ref[1].id})
    return JsonResponse({'error': 'Invalid request'}, status=400)


def read_users(request):
    users = []
    docs = db.collection('users').stream()
    for doc in docs:
        user = doc.to_dict()
        user['id'] = doc.id
        users.append(user)
    return JsonResponse({'users': users})


@csrf_exempt
def update_user(request, user_id):
    if request.method == 'POST':
        data = json.loads(request.body)
        db.collection('users').document(user_id).update(data)
        return JsonResponse({'status': 'User updated'})
    return JsonResponse({'error': 'Invalid request'}, status=400)


@csrf_exempt
def delete_user(request, user_id):
    if request.method == 'POST':
        db.collection('users').document(user_id).delete()
        return JsonResponse({'status': 'User deleted'})
    return JsonResponse({'error': 'Invalid request'}, status=400)



def home(request):
    return render(request, 'home.html')

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        role = request.POST.get('role')
        avatar = request.FILES.get('avatar')

        # Crée un utilisateur dans Firebase Authentication
        try:
            user_record = auth.create_user(
                email=email,
                password=password,
                display_name=username,
            )

            # Enregistre dans Firestore
            user_data = {
                'username': username,
                'email': email,
                'role': role,
            }
            if avatar:
                # Pour l'instant on ne stocke pas le fichier, tu pourras ajouter Storage + URL
                user_data['avatar'] = 'non-géré'

            FIRESTORE_DB.collection('users').document(user_record.uid).set(user_data)

            messages.success(request, 'Inscription réussie ! Connectez-vous.')
            return redirect('home')
            

        except Exception as e:
            messages.error(request, f'Erreur lors de l\'inscription : {e}')

    return render(request, 'users/register.html')

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            # ⚠️ firebase_admin n'a pas de méthode de login : on valide avec Firestore nous-mêmes
            users_ref = FIRESTORE_DB.collection('users')
            query = users_ref.where('email', '==', email).limit(1).stream()
            user_doc = next(query, None)

            if user_doc:
                user_data = user_doc.to_dict()
                # ATTENTION : On ne peut pas vérifier le password comme ça (Firebase le garde hashé)
                # On simule la connexion (à remplacer par Firebase Authentication côté client + token si tu veux plus de sécurité)
                # Ici on simplifie : tu peux comparer un password stocké en clair (pas recommandé)
                # Ou bien ajouter un champ 'fake_password' dans Firestore si tu veux tester ça

                if password == '123456':  # Remplace par ton test pour un vrai password
                    request.session['user'] = {
                        'uid': user_doc.id,
                        'email': user_data.get('email'),
                        'username': user_data.get('username'),
                        'role': user_data.get('role'),
                    }
                    return redirect('home')
                    
                else:
                    messages.error(request, 'Mot de passe incorrect.')
            else:
                messages.error(request, 'Utilisateur non trouvé.')

        except Exception as e:
            messages.error(request, f'Erreur lors de la connexion : {e}')

    return render(request, 'users/login.html')

def logout_view(request):
    django_logout(request)
    request.session.flush()
    messages.success(request, 'Vous avez été déconnecté.')
    return redirect('login')

def welcome(request):
    return render(request, 'welcome.html')

@csrf_exempt
def post_firebase_user(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

    try:
        data = json.loads(request.body)
        id_token = data.get('id_token')
        username = data.get('username')
        email = data.get('email')

        decoded_token = firebase_auth.verify_id_token(id_token)
        uid = decoded_token['uid']

        # Vérifie si un user Django existe déjà
        user, created = User.objects.get_or_create(username=uid, defaults={'email': email})

        # Stocke aussi le username Firebase si besoin
        user.first_name = username
        user.save()

        # Connecte l'utilisateur dans la session Django
        login(request, user)

        return JsonResponse({'status': 'ok'})

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)