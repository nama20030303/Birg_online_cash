"""Isolated MFA building blocks; real admin routes remain disabled.
Caller manages SQL transaction and must commit even for OTP replay state changes.
Never log passwords, OTPs, token values or decrypted secrets.
"""
import hashlib
import re
import secrets
from datetime import datetime, timedelta, timezone
from cryptography.fernet import Fernet, InvalidToken
import pyotp
from redis.exceptions import RedisError
from app.models.user import AdminUser
from app.models.admin_security import AdminSecurity, AdminSession
from app.security.passwords import verify_password

class AuthenticationFailed(Exception): pass
class AuthenticationUnavailable(Exception): pass
class TooManyAttempts(Exception): pass

DUMMY_HASH = '$2b$12$MZDX.v4KMYnQX/bjgXNUP.hdXLaRtL3XXDlzHWK1ZfqvSavv5yvdO'

def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()

class RedisLoginLimiter:
    """Per-source and per-account limits, atomic per key, fail closed if Redis fails."""
    def __init__(self, redis): self.redis = redis
    def check(self, email, source):
        script = """local n=redis.call('INCR',KEYS[1]); if n==1 then redis.call('EXPIRE',KEYS[1],ARGV[1]) end; return n"""
        try:
            for kind, value, limit in [('ip',source,20),('account',email.lower(),6)]:
                key='playearn:admin-login:'+kind+':'+digest(value)
                if int(self.redis.eval(script, 1, key, 60)) > limit:
                    raise TooManyAttempts()
        except RedisError as exc:
            raise AuthenticationUnavailable('Login protection unavailable') from exc

def enroll(db, admin_id, fernet_key, secret):
    """Call only from a trusted provisioning flow; rejects replacing existing MFA."""
    if not re.fullmatch(r'[A-Z2-7]{32}', secret or ''):
        raise ValueError('Invalid TOTP secret')
    admin=db.query(AdminUser).filter_by(id=admin_id, is_active=True).with_for_update().one_or_none()
    if admin is None or db.query(AdminSecurity).filter_by(admin_id=admin_id).first():
        raise ValueError('Admin unavailable or already enrolled')
    encrypted=Fernet(fernet_key).encrypt(secret.encode()).decode()
    db.add(AdminSecurity(admin_id=admin_id,totp_secret_ciphertext=encrypted,last_totp_counter=-1))
    db.flush()

def login(db, *, email, password, otp, source, key, limiter, now=None):
    """Return an opaque bearer token; DB stores only its hash. Caller commits."""
    limiter.check(email,source)
    now=now or datetime.now(timezone.utc)
    if now.tzinfo is None or not re.fullmatch(r'\d{6}',otp or '') or len(password.encode('utf-8')) > 72:
        raise AuthenticationFailed()
    admin=db.query(AdminUser).filter_by(email=email.lower(),is_active=True).with_for_update().one_or_none()
    password_ok = verify_password(password, admin.password_hash if admin else DUMMY_HASH)
    if not admin or admin.role not in ('admin','finance') or not password_ok:
        raise AuthenticationFailed()
    security=db.query(AdminSecurity).filter_by(admin_id=admin.id).with_for_update().one_or_none()
    if not security: raise AuthenticationFailed()
    try: secret=Fernet(key).decrypt(security.totp_secret_ciphertext.encode()).decode()
    except (ValueError, InvalidToken) as exc: raise AuthenticationUnavailable('MFA configuration unavailable') from exc
    # Accept adjacent 30-second windows, but consume the actual counter exactly once.
    counter=int(now.timestamp())//30
    totp=pyotp.TOTP(secret)
    matches=[c for c in (counter-1,counter,counter+1) if c>=0 and secrets.compare_digest(totp.at(c*30),otp)]
    accepted=max(matches,default=-1)
    if accepted <= security.last_totp_counter: raise AuthenticationFailed()
    security.last_totp_counter=accepted
    raw=secrets.token_urlsafe(32)
    db.add(AdminSession(admin_id=admin.id, token_hash=digest(raw), expires_at=now+timedelta(minutes=15), revoked=False))
    db.flush()
    return raw

def authenticate(db, token, now=None):
    now=now or datetime.now(timezone.utc)
    if not token or len(token)>128: raise AuthenticationFailed()
    session=db.query(AdminSession).filter(AdminSession.token_hash==digest(token),AdminSession.revoked==False,AdminSession.expires_at>now).one_or_none()
    if not session: raise AuthenticationFailed()
    admin=db.query(AdminUser).filter_by(id=session.admin_id,is_active=True).one_or_none()
    if not admin or admin.role not in ('admin','finance'): raise AuthenticationFailed()
    return admin

def revoke(db, token):
    session=db.query(AdminSession).filter_by(token_hash=digest(token)).with_for_update().one_or_none()
    if session: session.revoked=True
    db.flush()
