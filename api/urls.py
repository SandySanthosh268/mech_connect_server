from django.urls import path
from . import views

urlpatterns = [
    # Mechanics
    path('mechanics/approved/', views.ApprovedMechanicsView.as_view(), name='approved-mechanics'),
    path('mechanics/search/', views.SearchMechanicsView.as_view(), name='search-mechanics'),
    path('mechanics/profile/', views.MechanicProfileUpdateView.as_view(), name='mechanic-profile-update'),

    # Services
    path('services/mechanic/<int:mechanic_id>/', views.MechanicServicesView.as_view(), name='mechanic-services'),
    path('services/my-services/', views.MyServicesView.as_view(), name='my-services'),
    path('services/', views.ServiceCreateView.as_view(), name='service-create'),
    path('services/<int:pk>/', views.ServiceDeleteView.as_view(), name='service-delete'),

    # Vehicles
    path('vehicles/', views.VehicleListCreateView.as_view(), name='vehicle-list-create'),
    path('vehicles/<int:pk>/', views.VehicleDeleteView.as_view(), name='vehicle-delete'),

    # Bookings
    path('bookings/', views.BookingCreateView.as_view(), name='booking-create'),
    path('bookings/customer/', views.CustomerBookingsView.as_view(), name='customer-bookings'),
    path('bookings/mechanic/', views.MechanicBookingsView.as_view(), name='mechanic-bookings'),
    path('bookings/<int:pk>/status/', views.BookingStatusUpdateView.as_view(), name='booking-status-update'),

    # Ratings & Feedback
    path('ratings/', views.RatingCreateView.as_view(), name='rating-create'),
    path('ratings/check/<int:booking_id>/', views.BookingRatingCheckView.as_view(), name='rating-check'),
    path('ratings/mechanic/<int:mechanic_id>/', views.MechanicRatingsView.as_view(), name='mechanic-ratings'),
    path('feedback/', views.FeedbackCreateView.as_view(), name='feedback-create'),
    path('feedback/mechanic/<int:mechanic_id>/', views.MechanicFeedbackView.as_view(), name='mechanic-feedback'),

    # Pickups & Payments
    path('pickups/request/', views.PickupRequestView.as_view(), name='pickup-request'),
    path('pickups/<int:pk>/status/', views.PickupStatusUpdateView.as_view(), name='pickup-status-update'),
    path('payments/process/', views.PaymentProcessView.as_view(), name='payment-process'),

    # Admin
    path('admin/customers/', views.AdminCustomerListView.as_view(), name='admin-customers'),
    path('admin/mechanics/', views.AdminMechanicListView.as_view(), name='admin-mechanics'),
    path('admin/mechanics/pending/', views.AdminPendingMechanicsView.as_view(), name='admin-pending-mechanics'),
    path('admin/mechanics/<int:pk>/approve/', views.AdminApproveMechanicView.as_view(), name='admin-approve-mechanic'),
    path('admin/mechanics/<int:pk>/reject/', views.AdminRejectMechanicView.as_view(), name='admin-reject-mechanic'),
    path('admin/dashboard/stats/', views.AdminDashboardStatsView.as_view(), name='admin-dashboard-stats'),
]
