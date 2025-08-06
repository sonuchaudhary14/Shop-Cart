from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from store.models import Category, Product
from decimal import Decimal
import random
from django.core.files import File
import os


class Command(BaseCommand):
    help = 'Populate database with sample products and categories'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Create categories
        categories_data = [
            {
                'name': 'Electronics',
                'slug': 'electronics',
                'description': 'Latest electronic gadgets and devices'
            },
            {
                'name': 'Clothing',
                'slug': 'clothing',
                'description': 'Fashion and apparel for all ages'
            },
            {
                'name': 'Home & Garden',
                'slug': 'home-garden',
                'description': 'Everything for your home and garden'
            },
            {
                'name': 'Sports & Outdoors',
                'slug': 'sports-outdoors',
                'description': 'Sports equipment and outdoor gear'
            },
            {
                'name': 'Books',
                'slug': 'books',
                'description': 'Books for all interests and ages'
            },
            {
                'name': 'Toys & Games',
                'slug': 'toys-games',
                'description': 'Fun toys and games for everyone'
            }
        ]

        categories = []
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults=cat_data
            )
            categories.append(category)
            if created:
                self.stdout.write(f'Created category: {category.name}')

        # Sample products data with NPR prices
        products_data = [
            # Electronics
            {
                'name': 'Wireless Bluetooth Headphones',
                'slug': 'wireless-bluetooth-headphones',
                'category': categories[0],
                'description': 'High-quality wireless headphones with noise cancellation and long battery life.',
                'price': Decimal('8999.00'),
                'sale_price': Decimal('6999.00'),
                'stock': 50,
                'is_featured': True,
                'rating': Decimal('4.5'),
                'num_reviews': 128
            },
            {
                'name': 'Smartphone Pro Max',
                'slug': 'smartphone-pro-max',
                'category': categories[0],
                'description': 'Latest smartphone with advanced camera system and powerful processor.',
                'price': Decimal('99999.00'),
                'stock': 25,
                'is_featured': True,
                'rating': Decimal('4.8'),
                'num_reviews': 89
            },
            {
                'name': '4K Smart TV',
                'slug': '4k-smart-tv',
                'category': categories[0],
                'description': '55-inch 4K Ultra HD Smart TV with HDR and built-in streaming apps.',
                'price': Decimal('69999.00'),
                'sale_price': Decimal('59999.00'),
                'stock': 15,
                'rating': Decimal('4.6'),
                'num_reviews': 67
            },
            # Clothing
            {
                'name': 'Premium Cotton T-Shirt',
                'slug': 'premium-cotton-tshirt',
                'category': categories[1],
                'description': 'Comfortable and stylish cotton t-shirt available in multiple colors.',
                'price': Decimal('2499.00'),
                'stock': 100,
                'rating': Decimal('4.3'),
                'num_reviews': 156
            },
            {
                'name': 'Designer Jeans',
                'slug': 'designer-jeans',
                'category': categories[1],
                'description': 'High-quality designer jeans with perfect fit and modern style.',
                'price': Decimal('8999.00'),
                'sale_price': Decimal('6999.00'),
                'stock': 75,
                'is_featured': True,
                'rating': Decimal('4.4'),
                'num_reviews': 92
            },
            # Home & Garden
            {
                'name': 'Smart Coffee Maker',
                'slug': 'smart-coffee-maker',
                'category': categories[2],
                'description': 'Programmable coffee maker with smartphone control and built-in grinder.',
                'price': Decimal('14999.00'),
                'stock': 30,
                'rating': Decimal('4.7'),
                'num_reviews': 45
            },
            {
                'name': 'Garden Tool Set',
                'slug': 'garden-tool-set',
                'category': categories[2],
                'description': 'Complete set of essential garden tools for professional and home use.',
                'price': Decimal('7999.00'),
                'sale_price': Decimal('5999.00'),
                'stock': 40,
                'rating': Decimal('4.2'),
                'num_reviews': 78
            },
            # Sports & Outdoors
            {
                'name': 'Professional Yoga Mat',
                'slug': 'professional-yoga-mat',
                'category': categories[3],
                'description': 'Non-slip yoga mat with carrying strap, perfect for all types of yoga.',
                'price': Decimal('3999.00'),
                'stock': 60,
                'rating': Decimal('4.5'),
                'num_reviews': 134
            },
            {
                'name': 'Mountain Bike',
                'slug': 'mountain-bike',
                'category': categories[3],
                'description': 'High-performance mountain bike with suspension and durable frame.',
                'price': Decimal('59999.00'),
                'sale_price': Decimal('49999.00'),
                'stock': 10,
                'is_featured': True,
                'rating': Decimal('4.6'),
                'num_reviews': 23
            },
            # Books
            {
                'name': 'The Art of Programming',
                'slug': 'art-of-programming',
                'category': categories[4],
                'description': 'Comprehensive guide to modern programming techniques and best practices.',
                'price': Decimal('4999.00'),
                'stock': 80,
                'rating': Decimal('4.8'),
                'num_reviews': 189
            },
            {
                'name': 'Business Strategy Handbook',
                'slug': 'business-strategy-handbook',
                'category': categories[4],
                'description': 'Essential guide for entrepreneurs and business leaders.',
                'price': Decimal('3499.00'),
                'sale_price': Decimal('2499.00'),
                'stock': 45,
                'rating': Decimal('4.4'),
                'num_reviews': 67
            },
            # Toys & Games
            {
                'name': 'Educational Building Blocks',
                'slug': 'educational-building-blocks',
                'category': categories[5],
                'description': 'Creative building blocks that develop problem-solving skills.',
                'price': Decimal('2999.00'),
                'stock': 120,
                'rating': Decimal('4.6'),
                'num_reviews': 234
            },
            {
                'name': 'Board Game Collection',
                'slug': 'board-game-collection',
                'category': categories[5],
                'description': 'Family-friendly board games for all ages and skill levels.',
                'price': Decimal('4499.00'),
                'sale_price': Decimal('3499.00'),
                'stock': 35,
                'is_featured': True,
                'rating': Decimal('4.7'),
                'num_reviews': 156
            }
        ]

        image_map = {
            'wireless-bluetooth-headphones': 'headphones.jpg',
            'smartphone-pro-max': 'phone.jpg',
            '4k-smart-tv': 'tv.jpg',
            'designer-jeans': 'jeans.jpg',
            'mountain-bike': 'bike.jpg',
            'board-game-collection': 'boardgame.jpg',
        }
        image_files = [
            'headphones.jpg', 'phone.jpg', 'tv.jpg', 'jeans.jpg', 'bike.jpg', 'boardgame.jpg'
        ]
        # Create products
        for product_data in products_data:
            product, created = Product.objects.get_or_create(
                slug=product_data['slug'],
                defaults=product_data
            )
            if created:
                self.stdout.write(f'Created product: {product.name} - Rs. {product.price}')

            # Assign images to all products
            img_file = image_map.get(product.slug)
            if not img_file:
                img_file = random.choice(image_files)
            img_path = os.path.join('media', 'products', img_file)
            if os.path.exists(img_path):
                with open(img_path, 'rb') as f:
                    product.image.save(img_file, File(f), save=True)
                self.stdout.write(f'  -> Image assigned: {img_file}')

        self.stdout.write(
            self.style.SUCCESS('Successfully populated database with sample data!')
        )
        self.stdout.write(f'Created {len(categories)} categories and {len(products_data)} products')
        self.stdout.write('Note: Products are created without images. You can add images through the admin interface.') 