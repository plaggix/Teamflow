import os
import firebase_admin
from firebase_admin import credentials, firestore
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
FIREBASE_KEY_PATH = os.path.join(BASE_DIR, 'firebase', 'teamflow-key.json')

# Initialise Firebase
if not firebase_admin._apps:
    cred = credentials.Certificate(FIREBASE_KEY_PATH)
    firebase_admin.initialize_app(cred)

# Firestore client
db = firestore.client()
