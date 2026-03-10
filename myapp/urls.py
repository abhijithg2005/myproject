from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('manage-users/', views.manage_users, name='manage_users'),
    path('block-user/<int:user_id>/', views.block_user, name='block_user'),
    path('unblock-user/<int:user_id>/', views.unblock_user, name='unblock_user'),
    path('delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('edit-user/<int:user_id>/', views.edit_user, name='edit_user'),

    path('manage-providers/', views.manage_providers, name='manage_providers'),
    path('approve-provider/<int:provider_id>/', views.approve_provider, name='approve_provider'),
    path('block-provider/<int:provider_id>/', views.block_provider, name='block_provider'),
    path('delete-provider/<int:provider_id>/', views.delete_provider, name='delete_provider'),

    path('manage-services/', views.manage_services, name='manage_services'),
    path('add-service/', views.add_service, name='add_service'),
    path('edit-service/<int:service_id>/', views.edit_service, name='edit_service'),
    path('delete-service/<int:service_id>/', views.delete_service, name='delete_service'),
    path('services/', views.user_services, name='user_services'),path('service/<int:service_id>/', views.service_detail, name='service_detail'),
    path('add-review/<int:service_id>/', views.add_review, name='add_review'),
    path('book-service/<int:service_id>/', views.book_service, name='book_service'),
    path('my-bookings/', views.user_bookings, name='user_bookings'),
    path('manage-bookings/', views.manage_bookings, name='manage_bookings'),
    path('update-booking/<int:booking_id>/<str:status>/', views.update_booking_status, name='update_booking_status'),
    path('cancel-booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('profile/', views.profile_view, name='profile'),



    path('make-payment/<int:booking_id>/', views.make_payment, name='make_payment'),
    path('request-refund/<int:payment_id>/', views.request_refund, name='request_refund'),
    path('manage-payments/', views.manage_payments, name='manage_payments'),
    path('verify-payment/<int:payment_id>/', views.verify_payment, name='verify_payment'),
    path('approve-refund/<int:payment_id>/', views.approve_refund, name='approve_refund'),
    path('payment-history/', views.payment_history, name='payment_history'),
    path('reports/', views.reports_dashboard, name='reports_dashboard'),
    path('system-activity/', views.system_activity, name='system_activity'),



    path('provider/profile/', views.provider_profile, name='provider_profile'),

    path('provider/bookings/', views.provider_bookings, name='provider_bookings'),

    path('provider/accept/<int:booking_id>/', views.accept_booking, name='accept_booking'),

    path('provider/reject/<int:booking_id>/', views.reject_booking, name='reject_booking'),

    path('provider/complete/<int:booking_id>/', views.complete_booking, name='complete_booking'),
    path("my-earnings/", views.my_earnings, name="my_earnings"),
    path("my-ratings/", views.my_ratings, name="my_ratings"),

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


