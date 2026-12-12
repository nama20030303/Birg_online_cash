"""Manual payout provider: admin processes withdrawals by hand (first stage).
No private keys stored. Status 'completed' only after admin confirms tx_hash."""
from typing import Dict, Any

class ManualPayoutProvider:
    name = "manual"
    def validate_address(self, network: str, address: str) -> bool:
        if network == "TRC20":
            return address.startswith("T") and 26 <= len(address) <= 35
        if network == "TON":
            return len(address) >= 20 and len(address) <= 80
        return False
    def send(self, withdrawal: Dict[str, Any]) -> Dict[str, Any]:
        # Manual flow: admin sends externally and records tx_hash. Never auto-mark completed.
        return {"status": "manual_review", "message": "Ожидает ручной отправки администратором"}
