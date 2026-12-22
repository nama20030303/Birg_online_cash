import assert from 'node:assert/strict';
import { test } from 'node:test';
const base = process.env.PLAYEARN_TEST_URL || 'http://127.0.0.1:3000';
for (const path of ['/', '/login', '/register', '/dashboard', '/tasks', '/balance', '/withdraw', '/referrals', '/profile', '/support', '/faq', '/rules', '/privacy', '/admin']) {
  test(`page ${path} responds`, async () => {
    const response = await fetch(base + path);
    assert.equal(response.status, 200);
    assert.match(await response.text(), /PlayEarn/);
  });
}
test('API proxy returns task list', async () => {
  const response = await fetch(base + '/api/v1/tasks');
  assert.equal(response.status, 200);
  assert.ok(Array.isArray(await response.json()));
});
test('API proxy refuses withdrawals', async () => {
  const response = await fetch(base + '/api/v1/finance/withdrawals', {method:'POST', headers:{'content-type':'application/json'}, body:'{}'});
  assert.equal(response.status, 503);
});
