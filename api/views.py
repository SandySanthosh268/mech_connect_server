from rest_framework import generics, status, filters
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from django.db.models import Q, Avg

from .models import (
    MechanicProfile, Service, Vehicle, Booking,
    Rating, Feedback, PickupRequest, Payment
)
from .serializers import (
    MechanicProfileSerializer, MechanicProfileUpdateSerializer,
    ServiceSerializer, VehicleSerializer,
    BookingSerializer, BookingStatusUpdateSerializer,
    RatingSerializer, FeedbackSerializer,
    PickupRequestSerializer, PaymentSerializer,
    AdminCustomerSerializer, AdminMechanicSerializer,
)
from .permissions import IsAdmin, IsMechanic, IsCustomer

User = get_user_model()


def wrap(data, status_code=200):
    """Wrap response in {data: ...} to match Spring Boot format."""
    return Response({'data': data}, status=status_code)


# ─── Mixin to wrap list/create/update responses ─────────────
class WrapResponseMixin:
    """Wraps list/retrieve/create responses in {data: ...}."""

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return wrap(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return wrap(serializer.data, status.HTTP_201_CREATED)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return wrap(serializer.data)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return wrap(serializer.data)


# ═══════════════════════════════════════════════════════════════
# MECHANIC VIEWS
# ═══════════════════════════════════════════════════════════════

class ApprovedMechanicsView(WrapResponseMixin, generics.ListAPIView):
    """GET /api/mechanics/approved/"""
    serializer_class = MechanicProfileSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return MechanicProfile.objects.filter(is_approved=True)


class SearchMechanicsView(WrapResponseMixin, generics.ListAPIView):
    """GET /api/mechanics/search/?query=..."""
    serializer_class = MechanicProfileSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        query = self.request.query_params.get('query', '')
        qs = MechanicProfile.objects.filter(is_approved=True)
        if query:
            qs = qs.filter(
                Q(user__username__icontains=query) |
                Q(user__first_name__icontains=query) |
                Q(user__last_name__icontains=query) |
                Q(specialty__icontains=query) |
                Q(location__icontains=query)
            )
        return qs


class MechanicProfileUpdateView(WrapResponseMixin, generics.UpdateAPIView):
    """PUT /api/mechanics/profile/"""
    serializer_class = MechanicProfileUpdateSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        profile, _ = MechanicProfile.objects.get_or_create(user=self.request.user)
        return profile


# ═══════════════════════════════════════════════════════════════
# SERVICE VIEWS
# ═══════════════════════════════════════════════════════════════

class MechanicServicesView(WrapResponseMixin, generics.ListAPIView):
    """GET /api/services/mechanic/<mechanic_id>/"""
    serializer_class = ServiceSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        mechanic_id = self.kwargs['mechanic_id']
        return Service.objects.filter(mechanic_id=mechanic_id)


class MyServicesView(WrapResponseMixin, generics.ListAPIView):
    """GET /api/services/my-services/"""
    serializer_class = ServiceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Service.objects.filter(mechanic__user=self.request.user)


class ServiceCreateView(WrapResponseMixin, generics.CreateAPIView):
    """POST /api/services/"""
    serializer_class = ServiceSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        profile = MechanicProfile.objects.get(user=self.request.user)
        serializer.save(mechanic=profile)


class ServiceDeleteView(generics.DestroyAPIView):
    """DELETE /api/services/<id>/"""
    serializer_class = ServiceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Service.objects.filter(mechanic__user=self.request.user)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return wrap({'message': 'Deleted successfully'})


# ═══════════════════════════════════════════════════════════════
# VEHICLE VIEWS
# ═══════════════════════════════════════════════════════════════

class VehicleListCreateView(WrapResponseMixin, generics.ListCreateAPIView):
    """GET/POST /api/vehicles/"""
    serializer_class = VehicleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Vehicle.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class VehicleDeleteView(generics.DestroyAPIView):
    """DELETE /api/vehicles/<id>/"""
    serializer_class = VehicleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Vehicle.objects.filter(owner=self.request.user)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return wrap({'message': 'Deleted successfully'})


# ═══════════════════════════════════════════════════════════════
# BOOKING VIEWS
# ═══════════════════════════════════════════════════════════════

class BookingCreateView(WrapResponseMixin, generics.CreateAPIView):
    """POST /api/bookings/"""
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)


class CustomerBookingsView(WrapResponseMixin, generics.ListAPIView):
    """GET /api/bookings/customer/"""
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(customer=self.request.user).order_by('-created_at')


class MechanicBookingsView(WrapResponseMixin, generics.ListAPIView):
    """GET /api/bookings/mechanic/"""
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(mechanic__user=self.request.user).order_by('-created_at')


class BookingStatusUpdateView(generics.UpdateAPIView):
    """PATCH /api/bookings/<id>/status/"""
    serializer_class = BookingStatusUpdateSerializer
    permission_classes = [IsAuthenticated]
    queryset = Booking.objects.all()

    def partial_update(self, request, *args, **kwargs):
        booking = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking.status = serializer.validated_data['status']
        booking.save()
        return wrap(BookingSerializer(booking).data)


# ═══════════════════════════════════════════════════════════════
# RATING & FEEDBACK VIEWS
# ═══════════════════════════════════════════════════════════════

class RatingCreateView(WrapResponseMixin, generics.CreateAPIView):
    """POST /api/ratings/"""
    serializer_class = RatingSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)


class BookingRatingCheckView(APIView):
    """GET /api/ratings/check/<booking_id>/"""
    permission_classes = [IsAuthenticated]

    def get(self, request, booking_id):
        has_rating = Rating.objects.filter(booking_id=booking_id).exists()
        rating_data = None
        if has_rating:
            rating = Rating.objects.get(booking_id=booking_id)
            rating_data = {
                'id': rating.id,
                'score': rating.score,
                'comment': rating.comment,
                'created_at': rating.created_at,
            }
        return wrap({'has_rating': has_rating, 'rating': rating_data})


class MechanicRatingsView(WrapResponseMixin, generics.ListAPIView):
    """GET /api/ratings/mechanic/<mechanic_id>/"""
    serializer_class = RatingSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        mechanic_id = self.kwargs['mechanic_id']
        return Rating.objects.filter(mechanic_id=mechanic_id).order_by('-created_at')


class FeedbackCreateView(WrapResponseMixin, generics.CreateAPIView):
    """POST /api/feedback/"""
    serializer_class = FeedbackSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)


class MechanicFeedbackView(WrapResponseMixin, generics.ListAPIView):
    """GET /api/feedback/mechanic/<mechanic_id>/"""
    serializer_class = FeedbackSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        mechanic_id = self.kwargs['mechanic_id']
        return Feedback.objects.filter(mechanic_id=mechanic_id).order_by('-created_at')


# ═══════════════════════════════════════════════════════════════
# PICKUP & PAYMENT VIEWS
# ═══════════════════════════════════════════════════════════════

class PickupRequestView(WrapResponseMixin, generics.CreateAPIView):
    """POST /api/pickups/request/"""
    serializer_class = PickupRequestSerializer
    permission_classes = [IsAuthenticated]


class PickupStatusUpdateView(generics.UpdateAPIView):
    """PATCH /api/pickups/<id>/status/"""
    serializer_class = PickupRequestSerializer
    permission_classes = [IsAuthenticated]
    queryset = PickupRequest.objects.all()

    def partial_update(self, request, *args, **kwargs):
        pickup = self.get_object()
        new_status = request.data.get('status')
        if new_status:
            pickup.status = new_status
            pickup.save()
        return wrap(PickupRequestSerializer(pickup).data)


class PaymentProcessView(WrapResponseMixin, generics.CreateAPIView):
    """POST /api/payments/process/"""
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]


# ═══════════════════════════════════════════════════════════════
# ADMIN VIEWS
# ═══════════════════════════════════════════════════════════════

class AdminCustomerListView(WrapResponseMixin, generics.ListAPIView):
    """GET /api/admin/customers/"""
    serializer_class = AdminCustomerSerializer
    permission_classes = [IsAuthenticated, IsAdmin]

    def get_queryset(self):
        return User.objects.filter(role='ROLE_CUSTOMER')


class AdminMechanicListView(WrapResponseMixin, generics.ListAPIView):
    """GET /api/admin/mechanics/"""
    serializer_class = AdminMechanicSerializer
    permission_classes = [IsAuthenticated, IsAdmin]

    def get_queryset(self):
        return MechanicProfile.objects.all()


class AdminPendingMechanicsView(WrapResponseMixin, generics.ListAPIView):
    """GET /api/admin/mechanics/pending/"""
    serializer_class = AdminMechanicSerializer
    permission_classes = [IsAuthenticated, IsAdmin]

    def get_queryset(self):
        return MechanicProfile.objects.filter(is_approved=False)


class AdminApproveMechanicView(APIView):
    """PATCH /api/admin/mechanics/<id>/approve/"""
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, pk):
        try:
            profile = MechanicProfile.objects.get(pk=pk)
            profile.is_approved = True
            profile.save()
            return wrap({'message': 'Mechanic approved successfully'})
        except MechanicProfile.DoesNotExist:
            return Response({'error': 'Mechanic not found'}, status=status.HTTP_404_NOT_FOUND)


class AdminRejectMechanicView(APIView):
    """PATCH /api/admin/mechanics/<id>/reject/"""
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, pk):
        try:
            profile = MechanicProfile.objects.get(pk=pk)
            profile.is_approved = False
            profile.save()
            return wrap({'message': 'Mechanic rejected successfully'})
        except MechanicProfile.DoesNotExist:
            return Response({'error': 'Mechanic not found'}, status=status.HTTP_404_NOT_FOUND)


class AdminDashboardStatsView(APIView):
    """GET /api/admin/dashboard/stats/"""
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        total_customers = User.objects.filter(role='ROLE_CUSTOMER').count()
        total_mechanics = User.objects.filter(role='ROLE_MECHANIC').count()
        total_bookings = Booking.objects.count()
        pending_bookings = Booking.objects.filter(status='PENDING').count()
        completed_bookings = Booking.objects.filter(status='COMPLETED').count()
        pending_approvals = MechanicProfile.objects.filter(is_approved=False).count()

        return wrap({
            'totalCustomers': total_customers,
            'totalMechanics': total_mechanics,
            'totalBookings': total_bookings,
            'pendingBookings': pending_bookings,
            'completedBookings': completed_bookings,
            'pendingApprovals': pending_approvals,
        })
