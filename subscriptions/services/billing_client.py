import uuid


class BillingClient:
    def create_payment(self, *, user_id, amount, currency) -> uuid.UUID:
        # TODO: http call to billing service
        return uuid.uuid4()

    def request_refund(self, *, payment_id) -> None:
        # TODO: http call to billing service
        return None
