"""Mock adapter for local tests only. Never used in production."""
from typing import List, Dict, Any
from app.providers.base import TaskProviderAdapter

class MockAdapter(TaskProviderAdapter):
    slug = "mock"
    def fetch_tasks(self, user_id: str, user_ip: str = "127.0.0.1") -> List[Dict[str, Any]]:
        return []
    def build_offerwall_url(self, user_id: str) -> str | None:
        return None
    def verify_postback(self, params: Dict[str, Any]) -> bool:
        return True
