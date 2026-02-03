import uuid
from django.db import models


class Plan(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    name = models.CharField(max_length=255)
    duration = models.DurationField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=16)

    def __str__(self) -> str:
        return f"{self.name} ({self.amount} {self.currency})"


class Subscription(models.Model):
    class Status(models.TextChoices):
        PENDING_PAYMENT = "PENDING_PAYMENT"
        ACTIVE = "ACTIVE"
        CANCELLED = "CANCELLED"
        REFUND_REQUESTED = "REFUND_REQUESTED"
        REFUNDED = "REFUNDED"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user_id = models.UUIDField(db_index=True)
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="subscriptions")

    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()

    payment_id = models.UUIDField(db_index=True)
    status = models.CharField(max_length=32, choices=Status.choices, default=Status.PENDING_PAYMENT)

    def __str__(self) -> str:
        return f"{self.user_id} -> {self.plan_id} ({self.status})"
