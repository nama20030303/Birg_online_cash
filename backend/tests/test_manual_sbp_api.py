from decimal import Decimal
from uuid import uuid4
import pytest
from tests.conftest import client, TestingSession
from app.config import get_settings
from app.models.user import User, AdminUser
from app.models.finance import Wallet
from app.security.passwords import hash_password
from app.api.v1.manual_sbp import _attempts

@pytest.fixture
def sandbox(monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, 'sbp_sandbox_enabled', True)
    monkeypatch.setattr(settings, 'debug', True)
    monkeypatch.setattr(settings, 'database_url', 'sqlite:////data/sbp-sandbox-v2.db')
    _attempts.clear()
    db = TestingSession()
    db.add(AdminUser(email='admin@example.com', password_hash=hash_password('test-password-123'), role='admin', is_active=True))
    db.commit(); db.close()
    yield
    _attempts.clear()

def login_user(email):
    assert client.post('/api/v1/auth/register', json={'email':email,'password':'test-password-123'}).status_code == 201
    result = client.post('/api/v1/auth/login', json={'email':email,'password':'test-password-123'})
    assert result.status_code == 200
    return {'Authorization':'Bearer '+result.json()['access_token']}

def test_complete_sandbox_flow_and_access_controls(sandbox):
    user = login_user('alice@example.com')
    other = login_user('other@example.com')
    db=TestingSession()
    alice=db.query(User).filter_by(email='alice@example.com').one()
    alice_id=alice.id
    wallet=db.query(Wallet).filter_by(user_id=alice_id).one()
    wallet.available_rub=Decimal('500'); db.commit(); db.close()
    assert client.get('/api/v1/manual-sbp/status').json() == {'sandbox':True,'real_payouts':False}
    assert client.get('/api/v1/manual-sbp/admin/requests',headers=user).status_code == 403
    assert client.get('/api/v1/manual-sbp/admin/requests').status_code == 401
    data={'request_key':str(uuid4()),'phone':'+79990000000','bank_name':'Test bank','amount_rub':'150.00'}
    created=client.post('/api/v1/manual-sbp/requests',headers=user,json=data)
    assert created.status_code == 200, created.text
    wid=created.json()['id']
    assert client.post('/api/v1/manual-sbp/requests',headers=user,json=data).json()['id'] == wid
    assert client.get('/api/v1/manual-sbp/requests',headers=other).json() == []
    wrong=client.post('/api/v1/manual-sbp/admin/login',json={'email':'admin@example.com','password':'wrong'})
    assert wrong.status_code == 401
    login=client.post('/api/v1/manual-sbp/admin/login',json={'email':'admin@example.com','password':'test-password-123'})
    assert login.status_code == 200
    admin={'Authorization':'Bearer '+login.json()['access_token']}
    assert len(client.get('/api/v1/manual-sbp/admin/requests',headers=admin).json()) == 1
    path=f'/api/v1/manual-sbp/admin/requests/{wid}/action'
    assert client.post(path,headers=admin,json={'action':'complete','bank_reference':'test-reference'}).status_code == 409
    for action in ('review','approve','claim'):
        assert client.post(path,headers=admin,json={'action':action}).status_code == 200
    done=client.post(path,headers=admin,json={'action':'complete','bank_reference':'test-reference'})
    assert done.status_code == 200 and done.json()['status'] == 'completed'
    assert client.post(path,headers=admin,json={'action':'complete','bank_reference':'test-reference'}).status_code == 409
    db=TestingSession(); wallet=db.query(Wallet).filter_by(user_id=alice_id).one()
    assert wallet.available_rub==Decimal('350') and wallet.frozen_rub==Decimal('0')
    db.query(AdminUser).filter_by(email='admin@example.com').update({'is_active':False}); db.commit(); db.close()
    assert client.get('/api/v1/manual-sbp/admin/requests',headers=admin).status_code == 403

def test_sandbox_only_enabled_for_exact_database(monkeypatch):
    settings=get_settings(); monkeypatch.setattr(settings,'sbp_sandbox_enabled',True)
    monkeypatch.setattr(settings,'database_url','postgresql://production')
    assert client.get('/api/v1/manual-sbp/status').json()['sandbox'] is False
    assert client.get('/api/v1/manual-sbp/requests').status_code == 503
    assert client.post('/api/v1/manual-sbp/admin/login',json={'email':'x','password':'x'}).status_code == 503

def test_sandbox_admin_login_is_rate_limited(sandbox):
    for _ in range(5):
        assert client.post('/api/v1/manual-sbp/admin/login',json={'email':'admin@example.com','password':'wrong'}).status_code == 401
    assert client.post('/api/v1/manual-sbp/admin/login',json={'email':'admin@example.com','password':'test-password-123'}).status_code == 429

def test_debug_disabled_denies_sandbox(monkeypatch):
    settings=get_settings()
    monkeypatch.setattr(settings,'sbp_sandbox_enabled',True)
    monkeypatch.setattr(settings,'database_url','sqlite:////data/sbp-sandbox-v2.db')
    monkeypatch.setattr(settings,'debug',False)
    assert client.get('/api/v1/manual-sbp/status').json()['sandbox'] is False
    assert client.post('/api/v1/manual-sbp/requests',json={}).status_code == 503
