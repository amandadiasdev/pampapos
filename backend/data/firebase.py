import firebase_admin
from dotenv import load_dotenv
from firebase_admin import credentials, firestore

# Loading .env so GOOGLE_APPLICATION_CREDENTIALS points the SDK to the service account.
load_dotenv()

_db = None


def get_db():
    """Returns the Firestore client, initializing the app if necessary."""
    global _db
    if _db is None:
        if not firebase_admin._apps:
            cred = credentials.ApplicationDefault()
            firebase_admin.initialize_app(cred)
        _db = firestore.client()
    return _db
