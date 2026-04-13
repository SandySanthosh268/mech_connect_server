from django.contrib import admin
from .models import (
    MechanicProfile, Service, Vehicle, Booking,
    Rating, Feedback, PickupRequest, Payment
)


@admin.register(MechanicProfile)
class MechanicProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialty', 'is_approved', 'location')
    list_filter = ('is_approved',)
    search_fields = ('user__username', 'specialty', 'location')


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'mechanic', 'price')
    search_fields = ('name',)


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('owner', 'type', 'brand', 'model', 'registration_number')
    search_fields = ('brand', 'model', 'registration_number')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'mechanic', 'status', 'scheduled_at', 'created_at')
    list_filter = ('status',)
    search_fields = ('customer__username',)


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('customer', 'mechanic', 'score', 'created_at')


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('customer', 'mechanic', 'created_at')


@admin.register(PickupRequest)
class PickupRequestAdmin(admin.ModelAdmin):
    list_display = ('booking', 'status', 'created_at')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('booking', 'amount', 'transaction_id', 'status', 'created_at')
