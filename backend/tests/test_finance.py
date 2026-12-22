from tests.conftest import client, TestingSession
from app.models.finance import Withdrawal

def auth_headers():
    assert client.post('/api/v1/auth/register', json={'email':'fin@example.com', 'password':'password123'}).status_code == 201
    response = client.post('/api/v1/auth/login', json={'email':'fin@example.com', 'password':'password123'})
    return {'Authorization': 'Bearer ' + response.json()['access_token']}

def test_withdrawal_is_disabled():
    headers = auth_headers()
    response = client.post('/api/v1/finance/withdrawals', headers=headers, json={'network':'TRC20', 'wallet_address':'TTestAddress123456789012345678', 'amount_rub':'200'})
    assert response.status_code == 503
    db = TestingSession()
    assert db.query(Withdrawal).count() == 0
    db.close()

def test_wallet_endpoint():
    assert client.get('/api/v1/finance/wallet', headers=auth_headers()).status_code == 200

def test_admin_financial_actions_disabled():
    for path in ['/api/v1/admin/balance/adjust', '/api/v1/admin/withdrawals/id/action']:
        assert client.post(path, json={}).status_code == 503
