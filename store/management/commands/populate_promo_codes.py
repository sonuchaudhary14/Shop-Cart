from django.core.management.base import BaseCommand
from django.utils import timezone
from store.models import PromoCode
from datetime import timedelta


class Command(BaseCommand):
    help = 'Populate sample promo codes'

    def handle(self, *args, **options):
        # Clear existing promo codes
        PromoCode.objects.all().delete()
        
        # Create sample promo codes
        promo_codes = [
            {
                'code': 'WELCOME10',
                'description': 'Welcome discount - 10% off on your first order',
                'discount_type': 'percentage',
                'discount_value': 10.00,
                'min_order_amount': 100.00,
                'max_uses': 100,
                'valid_from': timezone.now(),
                'valid_until': timezone.now() + timedelta(days=30),
            },
            {
                'code': 'SAVE20',
                'description': 'Save 20% on orders above Rs. 500',
                'discount_type': 'percentage',
                'discount_value': 20.00,
                'min_order_amount': 500.00,
                'max_uses': 50,
                'valid_from': timezone.now(),
                'valid_until': timezone.now() + timedelta(days=60),
            },
            {
                'code': 'FLAT50',
                'description': 'Flat Rs. 50 off on any order',
                'discount_type': 'fixed',
                'discount_value': 50.00,
                'min_order_amount': 200.00,
                'max_uses': 200,
                'valid_from': timezone.now(),
                'valid_until': timezone.now() + timedelta(days=90),
            },
            {
                'code': 'SUMMER25',
                'description': 'Summer sale - 25% off on all items',
                'discount_type': 'percentage',
                'discount_value': 25.00,
                'min_order_amount': 300.00,
                'max_uses': 75,
                'valid_from': timezone.now(),
                'valid_until': timezone.now() + timedelta(days=45),
            },
            {
                'code': 'NEWUSER',
                'description': 'New user special - Rs. 100 off',
                'discount_type': 'fixed',
                'discount_value': 100.00,
                'min_order_amount': 150.00,
                'max_uses': 150,
                'valid_from': timezone.now(),
                'valid_until': timezone.now() + timedelta(days=120),
            },
        ]
        
        for promo_data in promo_codes:
            PromoCode.objects.create(**promo_data)
            self.stdout.write(
                self.style.SUCCESS(f'Created promo code: {promo_data["code"]}')
            )
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {len(promo_codes)} promo codes')
        ) 