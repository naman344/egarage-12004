import uuid
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from accounts.models import User
from .models import Garage, Service, Booking
from .forms import GarageForm, ServiceForm, BookingForm, PaymentForm


def home(request):
    services = Service.objects.select_related('garage').all()[:6]
    return render(request, 'home.html', {'services': services})


def services_list(request):
    query = request.GET.get('q', '')
    services = Service.objects.select_related('garage').all()
    if query:
        services = services.filter(
            Q(name__icontains=query) | Q(garage__name__icontains=query) | Q(garage__location__icontains=query)
        )
    return render(request, 'garage/services.html', {'services': services, 'query': query})


@login_required
def book_service(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.customer = request.user
            booking.service = service
            booking.status = 'pending'
            booking.paid = False
            booking.save()
            messages.success(request, 'Booking created! Please proceed to payment.')
            return redirect('payment', booking_id=booking.id)
    else:
        form = BookingForm()
    return render(request, 'garage/book_service.html', {'service': service, 'form': form})


@login_required
def payment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, customer=request.user)
    if booking.paid:
        messages.info(request, 'This booking is already paid.')
        return redirect('my_bookings')

    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            amount = booking.service.price
            if request.user.balance < amount:
                messages.error(request, f'Insufficient balance! Your balance: Rs. {request.user.balance:.0f}. Required: Rs. {amount:.0f}')
                return render(request, 'garage/payment.html', {'booking': booking, 'form': form})

            request.user.balance -= amount
            request.user.save()

            txn_id = 'TXN' + uuid.uuid4().hex[:10].upper()
            booking.paid = True
            booking.transaction_id = txn_id
            booking.save()

            return render(request, 'garage/payment_success.html', {
                'booking': booking,
                'amount': amount,
                'txn_id': txn_id,
                'new_balance': request.user.balance,
            })
    else:
        form = PaymentForm()

    return render(request, 'garage/payment.html', {'booking': booking, 'form': form})


@login_required
def my_bookings(request):
    if request.user.role != 'customer':
        messages.error(request, 'Access denied.')
        return redirect('home')
    bookings = Booking.objects.filter(customer=request.user).select_related('service__garage')
    return render(request, 'garage/my_bookings.html', {'bookings': bookings})


@login_required
def provider_dashboard(request):
    if request.user.role != 'provider':
        messages.error(request, 'Access denied. Provider account required.')
        return redirect('home')
    garages = Garage.objects.filter(provider=request.user)
    bookings = Booking.objects.filter(service__garage__in=garages).select_related('service__garage', 'customer')
    return render(request, 'garage/provider_dashboard.html', {'garages': garages, 'bookings': bookings})


@login_required
def update_booking_status(request, booking_id):
    if request.user.role not in ['provider', 'admin']:
        messages.error(request, 'Access denied.')
        return redirect('home')
    booking = get_object_or_404(Booking, id=booking_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['pending', 'in_progress', 'completed', 'cancelled']:
            booking.status = new_status
            booking.save()
            messages.success(request, f'Booking #{booking.id} status updated to {booking.get_status_display()}.')
    if request.user.role == 'admin':
        return redirect('admin_dashboard')
    return redirect('provider_dashboard')


# ——— ADMIN VIEWS ———

def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != 'admin':
            messages.error(request, 'Admin access required.')
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


@admin_required
def admin_dashboard(request):
    garages = Garage.objects.select_related('provider').all()
    services = Service.objects.select_related('garage').all()
    bookings = Booking.objects.select_related('service__garage', 'customer').all()
    users = User.objects.all()
    context = {
        'garages': garages,
        'services': services,
        'bookings': bookings,
        'users': users,
        'total_garages': garages.count(),
        'total_services': services.count(),
        'total_bookings': bookings.count(),
        'total_users': users.count(),
    }
    return render(request, 'garage/admin_dashboard.html', context)


@admin_required
def add_garage(request):
    if request.method == 'POST':
        form = GarageForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Garage added successfully!')
            return redirect('admin_dashboard')
    else:
        form = GarageForm()
    return render(request, 'garage/garage_form.html', {'form': form, 'action': 'Add Garage'})


@admin_required
def edit_garage(request, garage_id):
    garage = get_object_or_404(Garage, id=garage_id)
    if request.method == 'POST':
        form = GarageForm(request.POST, instance=garage)
        if form.is_valid():
            form.save()
            messages.success(request, 'Garage updated successfully!')
            return redirect('admin_dashboard')
    else:
        form = GarageForm(instance=garage)
    return render(request, 'garage/garage_form.html', {'form': form, 'action': 'Edit Garage', 'garage': garage})


@admin_required
def delete_garage(request, garage_id):
    garage = get_object_or_404(Garage, id=garage_id)
    if request.method == 'POST':
        garage.delete()
        messages.success(request, 'Garage deleted.')
    return redirect('admin_dashboard')


@admin_required
def add_service(request):
    if request.method == 'POST':
        form = ServiceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Service added successfully!')
            return redirect('admin_dashboard')
    else:
        form = ServiceForm()
    return render(request, 'garage/service_form.html', {'form': form, 'action': 'Add Service'})


@admin_required
def edit_service(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    if request.method == 'POST':
        form = ServiceForm(request.POST, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, 'Service updated successfully!')
            return redirect('admin_dashboard')
    else:
        form = ServiceForm(instance=service)
    return render(request, 'garage/service_form.html', {'form': form, 'action': 'Edit Service', 'service': service})


@admin_required
def delete_service(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    if request.method == 'POST':
        service.delete()
        messages.success(request, 'Service deleted.')
    return redirect('admin_dashboard')
