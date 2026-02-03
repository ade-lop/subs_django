from dataclasses import dataclass
from django.utils import timezone
from django.db import transaction

from subscriptions.models import Plan, Subscription
from .billing_client import BillingClient


@dataclass
class CreateSubscriptionResult:
    subscription: Subscription


class SubscriptionService:
    def __init__(self, billing: BillingClient | None = None):
        self.billing = billing or BillingClient()

    @transaction.atomic
    def create_subscription(self, *, user_id, plan_id) -> CreateSubscriptionResult:
        plan = Plan.objects.get(id=plan_id)

        now = timezone.now()
        starts_at = now
        ends_at = now + plan.duration

        payment_id = self.billing.create_payment(user_id=user_id, amount=plan.amount, currency=plan.currency)

        sub = Subscription.objects.create(
            user_id=user_id,
            plan=plan,
            starts_at=starts_at,
            ends_at=ends_at,
            payment_id=payment_id,
            status=Subscription.Status.PENDING_PAYMENT,
        )

        # TODO: Kafka producer (делают другие)
        # publish "subscription.created"

        return CreateSubscriptionResult(subscription=sub)

    @transaction.atomic
    def cancel(self, *, subscription_id):
        sub = Subscription.objects.select_for_update().get(id=subscription_id)
        sub.status = Subscription.Status.CANCELLED
        sub.save(update_fields=["status"])

    @transaction.atomic
    def request_refund(self, *, subscription_id):
        sub = Subscription.objects.select_for_update().get(id=subscription_id)
        self.billing.request_refund(payment_id=sub.payment_id)
        sub.status = Subscription.Status.REFUND_REQUESTED
        sub.save(update_fields=["status"])
