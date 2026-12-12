"""OfferwallAPI protocol helpers. Financial processing is deliberately disabled.
See docs/OFFERWALL_INTEGRATION.md before integration with a real account.
"""
import hashlib
import hmac
from urllib.parse import quote
from app.providers.base import TaskProviderAdapter
from app.config import get_settings

class OfferwallAPIAdapter(TaskProviderAdapter):
    slug = "offerwallapi"
    def __init__(self, api_key="", secret_key="", bearer_token="", base_url="https://offerwallapi.com"):
        settings = get_settings()
        self.api_key = api_key or settings.offerwall_api_key
        self.secret_key = secret_key or settings.offerwall_secret_key
        self.bearer_token = bearer_token or settings.offerwall_bearer_token
        self.base_url = base_url.rstrip('/')
    def build_offerwall_url(self, user_id):
        if not self.api_key:
            return None
        return f"{self.base_url}/offerwall/{quote(self.api_key, safe='')}/{quote(user_id, safe='')}"
    def verify_postback(self, params):
        if not self.secret_key or any(not isinstance(params.get(k), str) or not params[k] for k in ('subId', 'transId', 'reward', 'signature')):
            return False
        expected = hashlib.md5((params['subId'] + params['transId'] + params['reward'] + self.secret_key).encode()).hexdigest()
        return hmac.compare_digest(expected, params['signature'].lower())
    def fetch_tasks(self, user_id, user_ip=''):
        raise NotImplementedError('Feed mapping and user/geo isolation are not implemented')
