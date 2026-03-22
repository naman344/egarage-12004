from django.contrib import admin
from .models import Garage, Service, Booking


@admin.register(Garage)
class GarageAdmin(admin.ModelAdmin):
    list_display = ['name', 'location', 'contact', 'provider']
    list_filter = ['provider']
    search_fields = ['name', 'location']


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'garage']
    list_filter = ['garage']
    search_fields = ['name']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'service', 'date', 'status', 'paid']
    list_filter = ['status', 'paid']
    search_fields = ['customer__username', 'service__name']
    list_editable = ['status']
