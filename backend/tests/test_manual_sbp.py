from decimal import Decimal
from uuid import uuid4
import pytest
from tests.conftest import client, TestingSession
from app.models.user import User, AdminUser
from app.models.finance import Wallet
from app.models.sbp import ManualSbpWithdrawal, ManualSbpEvent
from app.services.manual_sbp import create_request, transition, Conflict, SbpError

@pytest.fixture
def account():
    db = TestingSession()
    u = User(email='sbp@example.com', password_hash='test', referral_code='SBPTEST1')
    db.add(u); db.add(AdminUser(id='admin', email='admin@example.com', password_hash='x', is_active=True)); db.flush()
    db.add(Wallet(user_id=u.id, available_rub=Decimal('500'), frozen_rub=Decimal('0'), pending_rub=0, total_earned_rub=0, available_usdt=0))
    db.commit(); uid = u.id
    yield db, uid
    db.close()

def create(db, uid, key=None, amount='150.00'):
    return create_request(db, user_id=uid, request_key=key or str(uuid4()), phone='+79990000000', bank_name='Test bank', amount_rub=Decimal(amount), minimum=Decimal('100'))

def test_reserve_retry_and_conflict(account):
    db, uid = account; key = str(uuid4())
    request = create(db, uid, key); db.commit()
    assert create(db, uid, key).id == request.id
    assert db.query(Wallet).filter_by(user_id=uid).one().available_rub == Decimal('350')
    assert db.query(ManualSbpEvent).count() == 1
    with pytest.raises(Conflict): create(db, uid, key, '175')
    with pytest.raises(SbpError): create(db, uid, amount='999')

def test_review_approve_confirm_and_duplicate(account):
    db, uid = account; row = create(db, uid); db.commit()
    for action in ('review', 'approve', 'claim'):
        transition(db, withdrawal_id=row.id, admin_id='admin', action=action); db.commit()
    with pytest.raises(SbpError): transition(db, withdrawal_id=row.id, admin_id='admin', action='complete')
    transition(db, withdrawal_id=row.id, admin_id='admin', action='complete', bank_reference='bank-ref-001'); db.commit()
    wallet = db.query(Wallet).filter_by(user_id=uid).one()
    assert wallet.frozen_rub == 0 and wallet.available_rub == Decimal('350')
    with pytest.raises(Conflict): transition(db, withdrawal_id=row.id, admin_id='admin', action='complete', bank_reference='bank-ref-001')
    with pytest.raises(Conflict): transition(db, withdrawal_id=row.id, admin_id='admin', action='reject', note='no')

def test_reject_refunds_once(account):
    db, uid = account; row = create(db, uid); db.commit()
    with pytest.raises(SbpError): transition(db, withdrawal_id=row.id, admin_id='admin', action='reject')
    transition(db, withdrawal_id=row.id, admin_id='admin', action='reject', note='Не прошла проверка'); db.commit()
    wallet = db.query(Wallet).filter_by(user_id=uid).one()
    assert wallet.available_rub == Decimal('500') and wallet.frozen_rub == 0
    with pytest.raises(Conflict): transition(db, withdrawal_id=row.id, admin_id='admin', action='reject', note='again')

def test_transaction_rollback(account):
    db, uid = account; create(db, uid); db.rollback()
    wallet = db.query(Wallet).filter_by(user_id=uid).one()
    assert wallet.available_rub == Decimal('500') and wallet.frozen_rub == 0
    assert db.query(ManualSbpWithdrawal).count() == 0
    assert db.query(ManualSbpEvent).count() == 0

@pytest.mark.parametrize('amount', ['0', '-1', '99.99', '100.001', 'NaN', 'Infinity'])
def test_invalid_amounts(account, amount):
    db, uid = account
    with pytest.raises(SbpError): create(db, uid, amount=amount)

def test_phone_validation(account):
    db, uid = account
    with pytest.raises(SbpError): create_request(db, user_id=uid, request_key=str(uuid4()), phone='123', bank_name='Bank', amount_rub=Decimal('100'), minimum=Decimal('100'))

def test_api_stays_disabled():
    assert client.post('/api/v1/manual-sbp/requests', json={}).status_code == 503
    assert client.get('/api/v1/manual-sbp/requests').status_code == 503
    assert client.get('/api/v1/manual-sbp/admin/requests').status_code == 503

def test_bank_reference_cannot_be_reused(account):
    db, uid = account
    first = create(db, uid); second = create(db, uid); db.commit()
    for row in (first, second):
        for action in ('review', 'approve', 'claim'):
            transition(db, withdrawal_id=row.id, admin_id='admin', action=action); db.commit()
    transition(db, withdrawal_id=first.id, admin_id='admin', action='complete', bank_reference='verified-ref-1'); db.commit()
    with pytest.raises(Conflict):
        transition(db, withdrawal_id=second.id, admin_id='admin', action='complete', bank_reference='verified-ref-1')
    db.rollback()
    assert db.query(ManualSbpWithdrawal).filter_by(id=second.id).one().status == 'processing'

def test_cannot_complete_before_approval(account):
    db, uid = account
    row = create(db, uid); db.commit()
    with pytest.raises(Conflict):
        transition(db, withdrawal_id=row.id, admin_id='admin', action='complete', bank_reference='some-ref')
    assert row.status == 'created'
