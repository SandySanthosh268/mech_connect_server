from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    MechanicProfile, Service, Vehicle, Booking,
    Rating, Feedback, PickupRequest, Payment
)

User = get_user_model()


# ─── Mechanic ────────────────────────────────────────────────

class MechanicUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'phone_number', 'address')


class MechanicProfileSerializer(serializers.ModelSerializer):
    user = MechanicUserSerializer(read_only=True)
    average_rating = serializers.SerializerMethodField()

    workshopName = serializers.CharField(source='workshop_name', read_only=True)
    phone = serializers.CharField(source='user.phone_number', read_only=True)
    address = serializers.CharField(source='user.address', read_only=True)
    name = serializers.SerializerMethodField()

    class Meta:
        model = MechanicProfile
        fields = ('id', 'user', 'bio', 'specialty', 'experience_years',
                  'is_approved', 'location', 'profile_picture', 'average_rating',
                  'workshopName', 'phone', 'address', 'name')
        read_only_fields = ('id', 'is_approved')

    def get_name(self, obj):
        full_name = f"{obj.user.first_name} {obj.user.last_name}".strip()
        return full_name if full_name else obj.user.username

    def get_average_rating(self, obj):
        ratings = obj.ratings.all()
        if ratings.exists():
            return round(sum(r.score for r in ratings) / ratings.count(), 1)
        return 0


class MechanicProfileUpdateSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source='user.first_name', required=False)
    last_name = serializers.CharField(source='user.last_name', required=False)
    email = serializers.EmailField(source='user.email', required=False)
    phone_number = serializers.CharField(source='user.phone_number', required=False)
    phone = serializers.CharField(source='user.phone_number', required=False)
    address = serializers.CharField(source='user.address', required=False)
    workshopName = serializers.CharField(source='workshop_name', required=False)

    class Meta:
        model = MechanicProfile
        fields = ('bio', 'workshop_name', 'specialty', 'experience_years', 'location',
                  'profile_picture', 'first_name', 'last_name', 'email',
                  'phone_number', 'phone', 'address', 'workshopName')

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', {})
        for attr, value in user_data.items():
            setattr(instance.user, attr, value)
        instance.user.save()

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


# ─── Service ─────────────────────────────────────────────────

class ServiceSerializer(serializers.ModelSerializer):
    mechanic_name = serializers.CharField(source='mechanic.user.username', read_only=True)

    class Meta:
        model = Service
        fields = ('id', 'mechanic', 'mechanic_name', 'name', 'description', 'price')
        read_only_fields = ('id', 'mechanic')


# ─── Vehicle ─────────────────────────────────────────────────

class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = ('id', 'owner', 'type', 'brand', 'model', 'registration_number')
        read_only_fields = ('id', 'owner')


# ─── Booking ─────────────────────────────────────────────────

class BookingRatingNestedSerializer(serializers.ModelSerializer):
    """Lightweight serializer for embedding rating data inside a booking."""
    customer_name = serializers.CharField(source='customer.username', read_only=True)

    class Meta:
        model = Rating
        fields = ('id', 'score', 'comment', 'customer_name', 'created_at')


class BookingSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.username', read_only=True)
    customer_phone = serializers.CharField(source='customer.phone_number', read_only=True)
    customer_email = serializers.EmailField(source='customer.email', read_only=True)
    customer_address = serializers.CharField(source='customer.address', read_only=True)
    mechanic_name = serializers.CharField(source='mechanic.user.username', read_only=True)
    service_name = serializers.CharField(source='service.name', read_only=True)
    vehicle_info = serializers.SerializerMethodField()
    has_rating = serializers.SerializerMethodField()
    rating_data = serializers.SerializerMethodField()


    mechanic_id = serializers.PrimaryKeyRelatedField(
        queryset=MechanicProfile.objects.all(), write_only=True, required=True
    )
    service_id = serializers.PrimaryKeyRelatedField(
        queryset=Service.objects.all(), write_only=True, required=True
    )
    vehicle_id = serializers.PrimaryKeyRelatedField(
        queryset=Vehicle.objects.all(), write_only=True, required=True
    )
    booking_date = serializers.DateTimeField(source='scheduled_at')
    pickup_required = serializers.BooleanField(write_only=True, required=False, default=False)
    pickup_address = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Booking
        fields = ('id', 'customer', 'customer_name', 'customer_phone', 'customer_email', 'customer_address',
                  'mechanic', 'mechanic_name',
                  'service', 'service_name', 'vehicle', 'vehicle_info',
                  'status', 'scheduled_at', 'created_at', 'updated_at', 'notes',
                  'mechanic_id', 'service_id', 'vehicle_id', 'booking_date',
                  'pickup_required', 'pickup_address',
                  'has_rating', 'rating_data')
        read_only_fields = ('id', 'customer', 'created_at', 'updated_at', 'mechanic', 'service', 'vehicle', 'scheduled_at', 'status')

    def get_vehicle_info(self, obj):
        if obj.vehicle:
            return f"{obj.vehicle.get_type_display()} {obj.vehicle.brand} {obj.vehicle.model}"
        return None

    def get_has_rating(self, obj):
        return hasattr(obj, 'rating')

    def get_rating_data(self, obj):
        if hasattr(obj, 'rating'):
            return BookingRatingNestedSerializer(obj.rating).data
        return None

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['pickup_required'] = hasattr(instance, 'pickup_request')
        if hasattr(instance, 'payment'):
            data['amount'] = instance.payment.amount
        elif instance.service:
            data['amount'] = instance.service.price
        else:
            data['amount'] = 0
        return data

    def create(self, validated_data):
        mechanic = validated_data.pop('mechanic_id')
        service = validated_data.pop('service_id')
        vehicle = validated_data.pop('vehicle_id')
        pickup_required = validated_data.pop('pickup_required', False)
        pickup_address = validated_data.pop('pickup_address', '')

        booking = Booking.objects.create(
            mechanic=mechanic,
            service=service,
            vehicle=vehicle,
            **validated_data
        )

        if pickup_required and pickup_address:
            PickupRequest.objects.create(booking=booking, pickup_location=pickup_address)

        return booking


class BookingStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Booking.STATUS_CHOICES)


# ─── Rating / Feedback ──────────────────────────────────────

class RatingSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.username', read_only=True)

    class Meta:
        model = Rating
        fields = ('id', 'booking', 'mechanic', 'customer', 'customer_name', 'score', 'comment', 'created_at')
        read_only_fields = ('id', 'customer', 'mechanic', 'created_at')

    def validate_booking(self, value):
        # Prevent duplicate ratings
        if Rating.objects.filter(booking=value).exists():
            raise serializers.ValidationError('You have already rated this booking.')
        # Ensure booking is completed/paid
        if value.status not in ('COMPLETED', 'PAYMENT_COMPLETED'):
            raise serializers.ValidationError('You can only rate completed bookings.')
        return value

    def create(self, validated_data):
        # Auto-set mechanic from the booking
        validated_data['mechanic'] = validated_data['booking'].mechanic
        return super().create(validated_data)


class FeedbackSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.username', read_only=True)

    class Meta:
        model = Feedback
        fields = ('id', 'booking', 'mechanic', 'customer', 'customer_name', 'content', 'created_at')
        read_only_fields = ('id', 'customer', 'created_at')


# ─── Pickup / Payment ───────────────────────────────────────

class PickupRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = PickupRequest
        fields = ('id', 'booking', 'pickup_location', 'status', 'created_at')
        read_only_fields = ('id', 'created_at')


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ('id', 'booking', 'amount', 'payment_method', 'transaction_id', 'status', 'created_at')
        read_only_fields = ('id', 'created_at')

    def create(self, validated_data):
        payment = super().create(validated_data)
        booking = payment.booking
        booking.status = 'PAYMENT_COMPLETED'
        booking.save()
        return payment


# ─── Admin ───────────────────────────────────────────────────

class AdminCustomerSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    phone = serializers.CharField(source='phone_number', read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'name', 'email', 'phone', 'address')

    def get_name(self, obj):
        full_name = f"{obj.first_name} {obj.last_name}".strip()
        return full_name if full_name else obj.username


class AdminMechanicSerializer(serializers.ModelSerializer):
    user = MechanicUserSerializer(read_only=True)
    workshop_name = serializers.SerializerMethodField()
    phone = serializers.CharField(source='user.phone_number', read_only=True)
    address = serializers.CharField(source='user.address', read_only=True)
    status = serializers.SerializerMethodField()

    class Meta:
        model = MechanicProfile
        fields = ('id', 'user', 'workshop_name', 'phone', 'address', 'status', 'bio', 'specialty', 'experience_years',
                  'is_approved', 'location', 'profile_picture')

    def get_workshop_name(self, obj):
        full_name = f"{obj.user.first_name} {obj.user.last_name}".strip()
        return full_name if full_name else (obj.user.username if obj.user else 'Workshop')

    def get_status(self, obj):
        return 'APPROVED' if obj.is_approved else 'PENDING'
