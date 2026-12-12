"""Key handling for the *local-only* isolated sandbox, never for production."""
import os
from pathlib import Path
from cryptography.fernet import Fernet
from app.config import get_settings
from app.security.sandbox import sandbox_enabled

KEY_PATH = Path('/data/sbp-sandbox-mfa.key')

def get_key():
    if not sandbox_enabled(get_settings()):
        raise RuntimeError('sandbox disabled')
    data = KEY_PATH.read_bytes().strip()
    Fernet(data)  # fail closed on malformed key
    return data

def initialize_key():
    if not sandbox_enabled(get_settings()):
        raise RuntimeError('sandbox disabled')
    try:
        fd = os.open(str(KEY_PATH), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        return get_key()
    with os.fdopen(fd, 'wb') as file:
        file.write(Fernet.generate_key())
    return get_key()
