"""PostgreSQL integration tests: set PLAYEARN_TEST_POSTGRES_URL to a dedicated
DB named playearn_sbp_test. Each test gets a temporary schema, removed afterwards.
Never point these tests at an operational database.
"""
import os
from decimal import Decimal
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker
from app.models.finance import Wallet
from app.models.sbp import ManualSbpWithdrawal, ManualSbpEvent, SbpLedgerEntry
from app.models.user import User
from app.services.manual_sbp import create_request, transition, Conflict, SbpError

URL = os.environ.get('PLAYEARN_TEST_POSTGRES_URL')
pytestmark = pytest.mark.skipif(not URL, reason='dedicated PostgreSQL test DB not configured')

@pytest.fixture
def pg():
    if make_url(URL).database != 'playearn_sbp_test':
        pytest.fail('Refusing to run: database must be named playearn_sbp_test')
    schema='sbptest_' + uuid4().hex
    admin_engine=create_engine(URL, isolation_level='AUTOCOMMIT')
    with admin_engine.connect() as c:
        c.exec_driver_sql(f'CREATE SCHEMA "{schema}"')
    engine=create_engine(URL, connect_args={'options':f'-csearch_path={schema},public'})
    try:
        root=Path(__file__).resolve().parents[2]
        # Run checked-in SQL, not metadata.create_all; PostgreSQL must enforce triggers.
        raw=engine.raw_connection()
        try:
            with raw.cursor() as cur:
                for n in ('001_initial.sql','002_manual_sbp.sql','003_sbp_ledger.sql','004_admin_mfa.sql','005_sbp_claim.sql'):
                    cur.execute((root/'database'/'migrations'/n).read_text())
            raw.commit()
        finally: raw.close()
        Session=sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
        db=Session(); user=User(email=f'{uuid4().hex}@example.com',password_hash='test',referral_code=uuid4().hex)
        db.add(user); db.flush(); db.add(Wallet(user_id=user.id, available_rub=Decimal('500'), frozen_rub=Decimal('0'), pending_rub=0,total_earned_rub=0,available_usdt=0)); db.commit()
        uid=user.id; db.close()
        yield engine, Session, uid
    finally:
        engine.dispose()
        with admin_engine.connect() as c: c.exec_driver_sql(f'DROP SCHEMA "{schema}" CASCADE')
        admin_engine.dispose()

def submit(db, uid, key, amount='300'):
    return create_request(db,user_id=uid,request_key=key,phone='+79990000000',bank_name='Test bank',amount_rub=Decimal(amount),minimum=Decimal('100'))

def parallel(fn):
    barrier=Barrier(2)
    def run(i):
        barrier.wait(timeout=10)
        return fn(i)
    with ThreadPoolExecutor(max_workers=2) as pool:
        return list(pool.map(run,range(2)))

def test_concurrent_reservations_cannot_overdraw(pg):
    engine,Session,uid=pg
    def work(_):
        db=Session()
        try:
            result=submit(db,uid,str(uuid4())); db.commit(); return result.id
        except SbpError:
            db.rollback(); return 'insufficient'
        finally: db.close()
    result=parallel(work)
    assert result.count('insufficient') == 1
    with Session() as db:
        wallet=db.query(Wallet).filter_by(user_id=uid).one()
        assert (wallet.available_rub,wallet.frozen_rub)==(Decimal('200'),Decimal('300'))
        assert db.query(ManualSbpWithdrawal).count()==1
        assert db.query(SbpLedgerEntry).count()==2

def test_concurrent_retry_reserves_once(pg):
    engine,Session,uid=pg; key=str(uuid4())
    def work(_):
        with Session() as db:
            row=submit(db,uid,key); db.commit(); return row.id
    result=parallel(work); assert result[0]==result[1]
    with Session() as db:
        assert db.query(ManualSbpWithdrawal).count()==1
        assert db.query(ManualSbpEvent).count()==1
        assert db.query(SbpLedgerEntry).count()==2

def test_concurrent_decisions_only_one_succeeds(pg):
    engine,Session,uid=pg
    with Session() as db:
        row=submit(db,uid,str(uuid4())); db.commit(); wid=row.id
    def work(_):
        with Session() as db:
            try:
                transition(db,withdrawal_id=wid,admin_id='admin',action='reject',note='test'); db.commit(); return 'ok'
            except Conflict:
                db.rollback(); return 'conflict'
    assert sorted(parallel(work)) == ['conflict','ok']
    with Session() as db:
        w=db.query(Wallet).filter_by(user_id=uid).one()
        assert (w.available_rub,w.frozen_rub)==(Decimal('500'),Decimal('0'))
        assert db.query(SbpLedgerEntry).count()==4

def test_unbalanced_and_mutated_ledger_rejected(pg):
    engine,Session,uid=pg
    with Session() as db:
        row=submit(db,uid,str(uuid4())); db.commit()
        entry=db.query(SbpLedgerEntry).first(); entry_id=entry.id
    with pytest.raises(Exception):
        with engine.begin() as c: c.execute(text('UPDATE sbp_ledger_entries SET amount_rub = 1 WHERE id=:id'),{'id':entry_id})
    with pytest.raises(Exception):
        with engine.begin() as c: c.execute(text('DELETE FROM manual_sbp_events WHERE withdrawal_id=:id'),{'id':row.id})
    with pytest.raises(Exception):
        with engine.begin() as c:
            c.execute(text("INSERT INTO manual_sbp_events(id,withdrawal_id,actor_id,action,amount_rub) VALUES (:eid,:wid,'x','reserve',1)"),{'eid':str(uuid4()),'wid':row.id})


def test_postgres_concurrent_totp_replay(pg):
    from datetime import datetime, timezone
    from cryptography.fernet import Fernet
    import pyotp
    from app.models.user import AdminUser
    from app.models.admin_security import AdminSession
    from app.security.passwords import hash_password
    from app.security.admin_mfa import enroll, login, AuthenticationFailed
    class Allow:
        def check(self, email, source): pass
    engine, Session, uid=pg
    key=Fernet.generate_key(); secret=pyotp.random_base32(); now=datetime.now(timezone.utc)
    with Session() as db:
        admin=AdminUser(email='mfa@example.com',password_hash=hash_password('secure-test-password'),role='admin',is_active=True)
        db.add(admin); db.flush(); enroll(db,admin.id,key,secret); db.commit()
    otp=pyotp.TOTP(secret).at(now.timestamp())
    def work(_):
        with Session() as db:
            try:
                login(db,email='mfa@example.com',password='secure-test-password',otp=otp,source='test',key=key,limiter=Allow(),now=now)
                db.commit(); return 'ok'
            except AuthenticationFailed:
                db.rollback(); return 'replay'
    assert sorted(parallel(work))==['ok','replay']
    with Session() as db: assert db.query(AdminSession).count()==1


def test_concurrent_claim_and_ambiguous_keeps_funds(pg):
    from app.models.user import AdminUser
    engine,Session,uid=pg
    with Session() as db:
        db.add(AdminUser(id='admin',email='ops@example.com',password_hash='x',role='finance',is_active=True))
        row=submit(db,uid,str(uuid4())); db.commit(); wid=row.id
        for action in ('review','approve'):
            transition(db,withdrawal_id=wid,admin_id='admin',action=action); db.commit()
    def work(_):
        with Session() as db:
            try:
                transition(db,withdrawal_id=wid,admin_id='admin',action='claim'); db.commit(); return 'ok'
            except Conflict:
                db.rollback(); return 'conflict'
    assert sorted(parallel(work))==['conflict','ok']
    with Session() as db:
        transition(db,withdrawal_id=wid,admin_id='admin',action='uncertain',note='Verify with bank'); db.commit()
        with pytest.raises(Conflict): transition(db,withdrawal_id=wid,admin_id='admin',action='reject',note='cancel')
        wallet=db.query(Wallet).filter_by(user_id=uid).one()
        assert (wallet.available_rub,wallet.frozen_rub)==(Decimal('200'),Decimal('300'))

def test_rollback_removes_request_and_entries(pg):
    engine, Session, uid=pg
    with Session() as db:
        submit(db,uid,str(uuid4())); db.rollback()
    with Session() as db:
        wallet=db.query(Wallet).filter_by(user_id=uid).one()
        assert (wallet.available_rub,wallet.frozen_rub)==(Decimal('500'),Decimal('0'))
        assert db.query(ManualSbpWithdrawal).count()==0
        assert db.query(ManualSbpEvent).count()==0
        assert db.query(SbpLedgerEntry).count()==0

def test_reference_unique_during_simultaneous_completion(pg):
    from app.models.user import AdminUser
    from sqlalchemy.exc import IntegrityError
    engine, Session, uid=pg
    with Session() as db:
        db.add(AdminUser(id='admin',email='worker@example.com',password_hash='x',role='finance',is_active=True))
        a=submit(db,uid,str(uuid4()),'150'); b=submit(db,uid,str(uuid4()),'150'); db.commit()
        ids=[a.id,b.id]
        for wid in ids:
            for action in ('review','approve','claim'):
                transition(db,withdrawal_id=wid,admin_id='admin',action=action); db.commit()
    def work(i):
        with Session() as db:
            try:
                transition(db,withdrawal_id=ids[i],admin_id='admin',action='complete',bank_reference='same-bank-reference')
                db.commit(); return 'ok'
            except (IntegrityError, Conflict):
                db.rollback(); return 'conflict'
    assert sorted(parallel(work)) == ['conflict','ok']
    with Session() as db:
        wallet=db.query(Wallet).filter_by(user_id=uid).one()
        assert (wallet.available_rub,wallet.frozen_rub)==(Decimal('200'),Decimal('150'))
        assert sorted(w.status for w in db.query(ManualSbpWithdrawal).all())==['completed','processing']

def test_negative_wallet_rejected_by_database(pg):
    engine,Session,uid=pg
    with pytest.raises(Exception):
        with engine.begin() as c:
            c.execute(text('UPDATE wallets SET available_rub=-1 WHERE user_id=:uid'),{'uid':uid})
    with pytest.raises(Exception):
        with engine.begin() as c:
            c.execute(text('UPDATE wallets SET frozen_rub=NULL WHERE user_id=:uid'),{'uid':uid})

def test_wrong_balanced_pair_rejected(pg):
    engine,Session,uid=pg
    with Session() as db:
        row=submit(db,uid,str(uuid4())); db.commit(); wid=row.id
    with pytest.raises(Exception):
        with engine.begin() as c:
            eid=str(uuid4())
            c.execute(text("INSERT INTO manual_sbp_events(id,withdrawal_id,actor_id,action,amount_rub) VALUES (:eid,:wid,'x','reserve',100)"),{'eid':eid,'wid':wid})
            for account,amount in [('available',-1),('frozen',1)]:
                c.execute(text('INSERT INTO sbp_ledger_entries(id,event_id,user_id,account,amount_rub) VALUES (:id,:eid,:uid,:account,:amount)'),{'id':str(uuid4()),'eid':eid,'uid':uid,'account':account,'amount':amount})
