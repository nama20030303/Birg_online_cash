from datetime import datetime, timedelta, timezone
import pytest
import pyotp
from cryptography.fernet import Fernet
from tests.conftest import TestingSession
from app.models.user import AdminUser
from app.models.admin_security import AdminSecurity, AdminSession
from app.security.passwords import hash_password
from app.security.admin_mfa import enroll, login, authenticate, revoke, AuthenticationFailed, AuthenticationUnavailable, RedisLoginLimiter, TooManyAttempts
from redis.exceptions import ConnectionError

class Allow:
    def check(self, email, source): pass

@pytest.fixture
def mfa():
    db=TestingSession(); key=Fernet.generate_key(); secret=pyotp.random_base32()
    admin=AdminUser(email='admin@example.com',password_hash=hash_password('test-password-123'),role='admin',is_active=True)
    db.add(admin); db.flush(); enroll(db,admin.id,key,secret); db.commit()
    yield db,key,secret,admin.id
    db.close()

def test_totp_login_replay_revocation_and_expiry(mfa):
    db,key,secret,aid=mfa; now=datetime(2026,1,1,tzinfo=timezone.utc); otp=pyotp.TOTP(secret).at(now.timestamp())
    args=dict(email='admin@example.com',password='test-password-123',source='127.0.0.1',key=key,limiter=Allow(),now=now)
    token=login(db,otp=otp,**args); db.commit()
    assert secret not in db.query(AdminSecurity).one().totp_secret_ciphertext
    assert token != db.query(AdminSession).one().token_hash
    assert authenticate(db,token,now=now).id == aid
    with pytest.raises(AuthenticationFailed): login(db,otp=otp,**args)
    with pytest.raises(AuthenticationFailed): authenticate(db,token,now=now+timedelta(minutes=16))
    revoke(db,token); db.commit()
    with pytest.raises(AuthenticationFailed): authenticate(db,token,now=now)

def test_bad_credentials_reenrollment_and_disabling(mfa):
    db,key,secret,aid=mfa; now=datetime(2026,1,1,tzinfo=timezone.utc)
    args=dict(email='admin@example.com',password='wrong',source='127.0.0.1',key=key,limiter=Allow(),now=now,otp=pyotp.TOTP(secret).at(now.timestamp()))
    with pytest.raises(AuthenticationFailed): login(db,**args)
    with pytest.raises(ValueError): enroll(db,aid,key,secret)
    args['password']='test-password-123'; token=login(db,**args); db.commit()
    admin=db.query(AdminUser).filter_by(id=aid).one(); admin.is_active=False; db.commit()
    with pytest.raises(AuthenticationFailed): authenticate(db,token,now=now)

def test_limiter_fail_closed():
    class Offline:
        def eval(self,*args): raise ConnectionError('offline')
    with pytest.raises(AuthenticationUnavailable): RedisLoginLimiter(Offline()).check('a@example.com','127.0.0.1')

def test_limiter_blocks_account():
    class Store:
        def __init__(self): self.keys={}
        def eval(self, script, num, key, ttl):
            self.keys[key]=self.keys.get(key,0)+1
            return self.keys[key]
    limiter=RedisLoginLimiter(Store())
    for _ in range(6): limiter.check('a@example.com','127.0.0.1')
    with pytest.raises(TooManyAttempts): limiter.check('a@example.com','127.0.0.1')

def test_redis_limiter_real_if_configured():
    import os
    from uuid import uuid4
    from redis import Redis
    from app.security.admin_mfa import digest
    url=os.environ.get('PLAYEARN_TEST_REDIS_URL')
    if not url: pytest.skip('Dedicated Redis test instance not configured')
    client=Redis.from_url(url, socket_connect_timeout=2, socket_timeout=2)
    source='test-'+str(uuid4()); email='test-'+str(uuid4())+'@example.com'
    limiter=RedisLoginLimiter(client)
    try:
        for _ in range(6): limiter.check(email,source)
        with pytest.raises(TooManyAttempts): limiter.check(email,source)
        assert 0 < client.ttl('playearn:admin-login:account:'+digest(email)) <= 60
    finally:
        client.delete('playearn:admin-login:account:'+digest(email),'playearn:admin-login:ip:'+digest(source))
