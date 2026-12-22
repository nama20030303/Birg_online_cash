"""CI-only black-box exercise of the isolated sandbox. No real payment is sent.
Run inside the backend container only. The guard refuses any other database.
"""
import os
from decimal import Decimal
from uuid import uuid4
import httpx
import pyotp
from app.config import get_settings
from app.security.sandbox import sandbox_enabled
from app.security.sandbox_mfa import get_key
from app.security.admin_mfa import enroll
from app.security.passwords import hash_password
from app.database import SessionLocal
from app.models.user import AdminUser, User
from app.models.finance import Wallet

if not sandbox_enabled(get_settings()):
    raise SystemExit('Refusing to create test data outside isolated sandbox')

secret=pyotp.random_base32()
with SessionLocal() as db:
    admin=AdminUser(email='ci-admin@example.com', password_hash=hash_password('ci-test-password-only'), role='admin', is_active=True)
    db.add(admin); db.flush(); enroll(db,admin.id,get_key(),secret); db.commit()

base = os.environ.get('PLAYEARN_SMOKE_API_BASE', 'http://127.0.0.1:8000')
if base not in ('http://127.0.0.1:8000', 'http://127.0.0.1:58000'):
    raise SystemExit('Refusing to send test data to a nonlocal service')
with httpx.Client(base_url=base + '/api/v1', timeout=10) as client:
    def check(response, expected):
        if response.status_code != expected: raise RuntimeError(f'Unexpected HTTP status {response.status_code}, expected {expected}')
        return response.json()
    assert check(client.get('/manual-sbp/status'),200) == {'sandbox':True,'real_payouts':False}
    check(client.post('/auth/register',json={'email':'ci-user@example.com','password':'ci-test-password-only'}),201)
    with SessionLocal() as db:
        user=db.query(User).filter_by(email='ci-user@example.com').one()
        db.query(Wallet).filter_by(user_id=user.id).one().available_rub=Decimal('500.00')
        db.commit()
    user_token=check(client.post('/auth/login',json={'email':'ci-user@example.com','password':'ci-test-password-only'}),200)['access_token']
    user_header={'Authorization':'Bearer '+user_token}
    request={'request_key':str(uuid4()),'phone':'+79990000000','bank_name':'CI test bank','amount_rub':'150.00'}
    created=check(client.post('/manual-sbp/requests',headers=user_header,json=request),200)
    assert check(client.post('/manual-sbp/requests',headers=user_header,json=request),200)['id']==created['id']
    admin_token=check(client.post('/manual-sbp/admin/login',json={'email':'ci-admin@example.com','password':'ci-test-password-only','otp':pyotp.TOTP(secret).now()}),200)['access_token']
    admin_header={'Authorization':'Bearer '+admin_token}
    assert len(check(client.get('/manual-sbp/admin/requests',headers=admin_header),200)) == 1
    path='/manual-sbp/admin/requests/'+created['id']+'/action'
    for action in ('review','approve','claim'):
        check(client.post(path,headers=admin_header,json={'action':action}),200)
    check(client.post(path,headers=admin_header,json={'action':'claim'}),409)
    check(client.post(path,headers=admin_header,json={'action':'uncertain','note':'CI test reconciliation'}),200)
    check(client.post(path,headers=admin_header,json={'action':'reject','note':'do not refund ambiguous transfer'}),409)
    done=check(client.post(path,headers=admin_header,json={'action':'complete','bank_reference':'ci-fake-reference'}),200)
    assert done['status']=='completed'
    check(client.post('/manual-sbp/admin/logout',headers=admin_header),200)
    check(client.get('/manual-sbp/admin/requests',headers=admin_header),403)
    wallet=check(client.get('/finance/wallet',headers=user_header),200)
    assert Decimal(wallet['available_rub'])==Decimal('350') and Decimal(wallet['frozen_rub'])==0
print('Isolated sandbox flow passed; no real payment was made.')
