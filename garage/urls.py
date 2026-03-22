from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('services/', views.services_list, name='services'),
    path('book/<int:service_id>/', views.book_service, name='book_service'),
    path('payment/<int:booking_id>/', views.payment, name='payment'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),

    # Provider
    path('provider/', views.provider_dashboard, name='provider_dashboard'),
    path('booking/<int:booking_id>/status/', views.update_booking_status, name='update_booking_status'),

    # Admin
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/garage/add/', views.add_garage, name='add_garage'),
    path('admin/garage/<int:garage_id>/edit/', views.edit_garage, name='edit_garage'),
    path('admin/garage/<int:garage_id>/delete/', views.delete_garage, name='delete_garage'),
    path('admin/service/add/', views.add_service, name='add_service'),
    path('admin/service/<int:service_id>/edit/', views.edit_service, name='edit_service'),
    path('admin/service/<int:service_id>/delete/', views.delete_service, name='delete_service'),
]
