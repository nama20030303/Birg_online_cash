from abc import ABC, abstractmethod
from typing import List, Dict, Any

class TaskProviderAdapter(ABC):
    slug: str = "base"

    @abstractmethod
    def fetch_tasks(self, user_id: str, user_ip: str = "127.0.0.1") -> List[Dict[str, Any]]:
        """Return list of normalized task dicts."""
        raise NotImplementedError

    @abstractmethod
    def build_offerwall_url(self, user_id: str) -> str | None:
        raise NotImplementedError

    @abstractmethod
    def verify_postback(self, params: Dict[str, Any]) -> bool:
        raise NotImplementedError
