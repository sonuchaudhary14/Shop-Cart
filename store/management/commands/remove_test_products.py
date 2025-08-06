from django.core.management.base import BaseCommand
from store.models import Product, Category


class Command(BaseCommand):
    help = 'Remove test products from the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--all',
            action='store_true',
            help='Remove all products (use with caution)',
        )
        parser.add_argument(
            '--category',
            type=str,
            help='Remove products from specific category',
        )

    def handle(self, *args, **options):
        if options['all']:
            # Remove all products
            count = Product.objects.count()
            Product.objects.all().delete()
            self.stdout.write(
                self.style.SUCCESS(f'Successfully removed {count} products')
            )
        elif options['category']:
            # Remove products from specific category
            try:
                category = Category.objects.get(slug=options['category'])
                count = Product.objects.filter(category=category).count()
                Product.objects.filter(category=category).delete()
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully removed {count} products from category "{category.name}"')
                )
            except Category.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f'Category "{options["category"]}" not found')
                )
        else:
            # Remove products with "test" in the name
            test_products = Product.objects.filter(name__icontains='test')
            count = test_products.count()
            test_products.delete()
            self.stdout.write(
                self.style.SUCCESS(f'Successfully removed {count} test products')
            ) 