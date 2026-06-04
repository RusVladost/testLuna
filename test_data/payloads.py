
import uuid
from datetime import datetime


def generate_payment_id() -> str:
    return str(uuid.uuid4())


def get_payment_payload(
        payment_id: str,
        amount: float = 1.00,
        currency: str = "643",
        account: str = "+79031234567"
) -> dict:
    return {
        "id": payment_id,
        "sum": {
            "amount": amount,
            "currency": currency
        },
        "paymentMethod": {
            "type": "Account",
            "accountId": "643"
        },
        "fields": {
            "account": account
        },
        "comment": f"Test payment created at {datetime.now().isoformat()}"
    }