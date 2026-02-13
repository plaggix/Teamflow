import firebase_admin
from firebase_admin import auth as firebase_auth
from django.utils.deprecation import MiddlewareMixin
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser

User = get_user_model()

class FirebaseAuthMiddleware(MiddlewareMixin):
    def process_request(self, request):
        token = request.COOKIES.get('firebase_token')
        request.firebase_user = None
        request.user_uid = None

        if not token:
            request.user = AnonymousUser()
            return

        try:
            decoded_token = firebase_auth.verify_id_token(token)
            request.firebase_user = decoded_token
            request.user_uid = decoded_token['uid']
            request.user_email = decoded_token.get('email')
            
            # Facultatif : associer à un user Django fictif
            user, _ = User.objects.get_or_create(username=request.user_uid)
            request.user = user
        except Exception as e:
            print("Firebase auth failed:", e)
            request.user = AnonymousUser()