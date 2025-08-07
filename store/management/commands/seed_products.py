import random
from django.core.management.base import BaseCommand
from faker import Faker # type: ignore
from store.models import Product  # Adjust if your model is elsewhere

fake = Faker()

class Command(BaseCommand):
    help = 'Generate fake products with real image URLs'

    def handle(self, *args, **kwargs):
        for _ in range(100):
            name = fake.unique.word().capitalize()
            description = fake.text(max_nb_chars=200)
            price = round(random.uniform(10.0, 999.99), 2)
            stock = random.randint(1, 100)
            image_url = f"https://picsum.photos/seed/{fake.uuid4()}/300/300"

            Product.objects.create(
                name=name,
                description=description,
                price=price,
                stock=stock,
                image=image_url  # Assuming `image` is a URL field or compatible
            )

        self.stdout.write(self.style.SUCCESS('✅ 100 fake products created successfully!'))
