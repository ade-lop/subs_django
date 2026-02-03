from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Plan, Subscription
from .serializers import PlanSerializer, SubscriptionSerializer, SubscriptionCreateSerializer
from .services.subscriptions import SubscriptionService


class PlanViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Plan.objects.all().order_by("-created_at")
    serializer_class = PlanSerializer


class SubscriptionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Subscription.objects.all().order_by("-starts_at")
    serializer_class = SubscriptionSerializer

    def list(self, request, *args, **kwargs):
        user_id = request.query_params.get("user_id")
        qs = self.get_queryset()
        if user_id:
            qs = qs.filter(user_id=user_id)
        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(self.get_serializer(page, many=True).data)
        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=False, methods=["post"], url_path="create")
    def create_subscription(self, request):
        ser = SubscriptionCreateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        svc = SubscriptionService()
        res = svc.create_subscription(
            user_id=ser.validated_data["user_id"],
            plan_id=ser.validated_data["plan_id"],
        )

        return Response(SubscriptionSerializer(res.subscription).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        SubscriptionService().cancel(subscription_id=pk)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="refund")
    def refund(self, request, pk=None):
        SubscriptionService().request_refund(subscription_id=pk)
        return Response(status=status.HTTP_204_NO_CONTENT)
