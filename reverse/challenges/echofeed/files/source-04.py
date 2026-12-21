import hashlib

def derive_session_code(username: str) -> str:
    username = username.strip()
    data = f"echofeed-session-secret-2026:{username}".encode()
    return hashlib.sha256(data).hexdigest()
