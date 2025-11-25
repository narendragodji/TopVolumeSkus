from azure.identity import DefaultAzureCredential
from datetime import datetime, timedelta
import threading

class TokenManager:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(TokenManager, cls).__new__(cls)
            cls._credential = DefaultAzureCredential()
            cls._token = None
            cls._expiry = None
        return cls._instance

    def get_token(self):
        with self._lock:
            if self._token is None or self._is_expired():
                self._refresh_token()
            return self._token

    def _refresh_token(self):
        token_obj = self._credential.get_token("https://cognitiveservices.azure.com/.default")
        self._token = token_obj.token
        self._expiry = datetime.utcfromtimestamp(token_obj.expires_on)
        print(f"🔐 Token refreshed — expires at {self._expiry}")

    def _is_expired(self):
        if self._expiry is None:
            return True
        return datetime.utcnow() >= self._expiry - timedelta(seconds=60)

# Optional helper
def get_auth_headers():
    token = TokenManager().get_token()
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
