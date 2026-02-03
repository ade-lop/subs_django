from django.contrib import admin
from .models import Plan, Subscription


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "amount", "currency", "duration", "created_at")
    search_fields = ("name",)
    ordering = ("-created_at",)


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("id", "user_id", "plan", "status", "starts_at", "ends_at", "payment_id")
    list_filter = ("status",)
    search_fields = ("user_id", "payment_id", "plan__name")
    ordering = ("-starts_at",)

    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
