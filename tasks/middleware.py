import firebase_admin
from firebase_admin import auth

class FirebaseMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # On récupère le cookie nommé 'session' (celui qu'on a défini dans le JS)
        session_token = request.COOKIES.get('session')
        
        request.user_uid = None
        
        if session_token:
            try:
                # On vérifie l'ID Token envoyé par le navigateur
                # Note: auth.verify_id_token est utilisé pour les ID Tokens simples
                decoded_token = auth.verify_id_token(session_token)
                request.user_uid = decoded_token['uid']
            except Exception as e:
                print(f"Erreur Middleware Firebase: {e}")
                request.user_uid = None

        return self.get_response(request)