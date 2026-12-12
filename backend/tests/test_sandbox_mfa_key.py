from pathlib import Path
import pytest
from cryptography.fernet import Fernet
from app.config import get_settings
from app.security import sandbox_mfa

def test_key_created_once_with_private_permissions(tmp_path, monkeypatch):
    settings=get_settings()
    monkeypatch.setattr(settings,'sbp_sandbox_enabled',True)
    monkeypatch.setattr(settings,'debug',True)
    monkeypatch.setattr(settings,'database_url','sqlite:////data/sbp-sandbox-v2.db')
    monkeypatch.setattr(sandbox_mfa,'KEY_PATH',tmp_path/'key')
    first=sandbox_mfa.initialize_key()
    assert len(first)==44
    assert sandbox_mfa.initialize_key()==first
    assert (sandbox_mfa.KEY_PATH.stat().st_mode & 0o777)==0o600
    assert Fernet(first).decrypt(Fernet(first).encrypt(b'test'))==b'test'

def test_bad_existing_key_does_not_get_replaced(tmp_path,monkeypatch):
    settings=get_settings()
    monkeypatch.setattr(settings,'sbp_sandbox_enabled',True)
    monkeypatch.setattr(settings,'debug',True)
    monkeypatch.setattr(settings,'database_url','sqlite:////data/sbp-sandbox-v2.db')
    path=tmp_path/'key';path.write_bytes(b'invalid')
    monkeypatch.setattr(sandbox_mfa,'KEY_PATH',path)
    with pytest.raises(ValueError): sandbox_mfa.initialize_key()
    assert path.read_bytes()==b'invalid'
