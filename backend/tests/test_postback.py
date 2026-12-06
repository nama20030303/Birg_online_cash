import hashlib
from tests.conftest import client, TestingSession
from app.models.finance import Transaction
from app.providers.offerwallapi import OfferwallAPIAdapter

def test_signature_uses_exact_wire_values():
    secret = 'unit-test-secret'
    params = {'subId': ' user ', 'transId': 't1', 'reward': '1.00'}
    params['signature'] = hashlib.md5((params['subId'] + params['transId'] + params['reward'] + secret).encode()).hexdigest()
    adapter = OfferwallAPIAdapter(secret_key=secret)
    assert adapter.verify_postback(params)
    assert not adapter.verify_postback({**params, 'subId': 'user'})
    assert not adapter.verify_postback({**params, 'reward': '1.0'})

def test_postback_fails_closed_and_does_not_credit():
    for _ in range(2):
        response = client.get('/api/v1/postbacks/offerwallapi', params={'subId':'u', 'transId':'t', 'reward':'1', 'status':'1', 'signature':'fake'})
        assert response.status_code == 503
    db = TestingSession()
    assert db.query(Transaction).count() == 0
    db.close()
