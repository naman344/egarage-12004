from django.core.management.base import BaseCommand
from accounts.models import User
from garage.models import Garage, Service


class Command(BaseCommand):
    help = 'Seed initial demo data for eGarage'

    def handle(self, *args, **kwargs):
        # Create users
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@egarage.com',
                password='admin123',
                first_name='Admin',
                last_name='User',
                role='admin',
                balance=99999,
            )
            self.stdout.write(self.style.SUCCESS('Created admin user'))

        if not User.objects.filter(username='provider').exists():
            provider = User.objects.create_user(
                username='provider',
                email='provider@egarage.com',
                password='provider123',
                first_name='Rajesh',
                last_name='Patel',
                role='provider',
                phone='9876543210',
                balance=0,
            )
            self.stdout.write(self.style.SUCCESS('Created provider user'))
        else:
            provider = User.objects.get(username='provider')

        if not User.objects.filter(username='customer').exists():
            User.objects.create_user(
                username='customer',
                email='customer@egarage.com',
                password='customer123',
                first_name='Amit',
                last_name='Shah',
                role='customer',
                phone='9898989898',
                balance=5000,
            )
            self.stdout.write(self.style.SUCCESS('Created customer user'))

        # Create Garages
        g1, _ = Garage.objects.get_or_create(name='QuickFix Garage', defaults={
            'location': 'Ahmedabad, Gujarat',
            'contact': '+91 98765 43210',
            'provider': provider,
        })
        g2, _ = Garage.objects.get_or_create(name='SpeedCare Auto', defaults={
            'location': 'Surat, Gujarat',
            'contact': '+91 87654 32109',
            'provider': provider,
        })
        g3, _ = Garage.objects.get_or_create(name='Elite Motors', defaults={
            'location': 'Vadodara, Gujarat',
            'contact': '+91 76543 21098',
            'provider': provider,
        })
        self.stdout.write(self.style.SUCCESS('Garages ready'))

        # Create Services
        services_data = [
            {'name': 'Full Car Service', 'price': 1200, 'garage': g1},
            {'name': 'Oil Change & Filter', 'price': 450, 'garage': g1},
            {'name': 'Brake Inspection & Repair', 'price': 800, 'garage': g1},
            {'name': 'Tyre Rotation & Balancing', 'price': 350, 'garage': g2},
            {'name': 'AC Service & Recharge', 'price': 999, 'garage': g2},
            {'name': 'Car Wash & Polish', 'price': 299, 'garage': g2},
            {'name': 'Engine Diagnostics', 'price': 600, 'garage': g3},
            {'name': 'Battery Check & Replacement', 'price': 750, 'garage': g3},
        ]

        for s in services_data:
            Service.objects.get_or_create(name=s['name'], garage=s['garage'], defaults={'price': s['price']})

        self.stdout.write(self.style.SUCCESS('Services ready'))
        self.stdout.write(self.style.SUCCESS('\n✓ Demo data seeded successfully!'))
        self.stdout.write('\nLogin credentials:')
        self.stdout.write('  Admin:    admin / admin123')
        self.stdout.write('  Provider: provider / provider123')
        self.stdout.write('  Customer: customer / customer123')
