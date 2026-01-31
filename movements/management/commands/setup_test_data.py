"""
MODULE: Automated Data Seeding & Stress Testing Engine

This script automates the generation of large-scale financial and geospatial
datasets to validate system performance and PostGIS spatial queries.

CORE CAPABILITIES:
- Bulk Data Injection: Efficiently creates thousands of records using
'transaction.atomic()' and 'bulk_create()' for maximum database performance.

- Randomized Geospatial Synthesis: Generates random latitude/longitude pairs
stored as PostGIS Point objects (SRID 4326) to simulate global transactions.

- Intelligent Business Logic: Automatically applies negative signs to random
'Expense' movements and positive signs to 'Income', mirroring real app logic.

- Temporal Distribution: Distributes movements across a wide timeline by
applying random time offsets (timedelta) to simulate historical data.
- Batch Processing: Implements a batch-based generation loop with progress
tracking to manage memory usage during massive data insertions.

"""

import argparse
import random
from datetime import timedelta
from typing import Any

from django.contrib.gis.geos import Point
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from timezonefinder import TimezoneFinder

from categories.models import Category
from movements.models import Movement


class Command(BaseCommand):
    help = 'Generates geospatial test data with automatic category creation.'

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        # Allows passing the number of records from the terminal
        parser.add_argument('total', type=int, help='Indicates the number of records to generate')

    def handle(self, *args: Any, **options: Any) -> None:
        total_records = options['total']
        batch_size = 10000
        tf = TimezoneFinder()
        now = timezone.now()

        # Step 1: Ensure categories exist
        self.stdout.write('Step 1: Checking for categories...')
        categories = list(Category.objects.all())

        if not categories:
            self.stdout.write('No categories found. Creating default ones...')
            default_categories = [
                ('Salary', 'Income'),
                ('Bonus', 'Income'),
                ('Food', 'Expense'),
                ('Transport', 'Expense'),
                ('Rent', 'Expense'),
            ]
            for name, cat_type in default_categories:
                cat = Category.objects.create(name=name, type=cat_type)
                categories.append(cat)
            self.stdout.write(self.style.SUCCESS(f'Created {len(categories)} default categories.'))

        # Step 2: Pre-calculate valid land coordinates (Skipping Oceans & Antarctica)
        self.stdout.write('Step 2: Finding valid land coordinates...')
        sample_locations = []
        while len(sample_locations) < 100:
            lat = random.uniform(-90.0, 90.0)
            lng = random.uniform(-180.0, 180.0)
            tz_name = tf.timezone_at(lng=lng, lat=lat)

            # Filtering for real land locations
            if tz_name and not tz_name.startswith('Etc') and not tz_name.startswith('Antarctica'):
                loc_name = tz_name.split('/')[0]
                sample_locations.append((lat, lng, loc_name))

        # Step 3: Massive Batch Insertion
        self.stdout.write(f'Step 3: Generating {total_records} records in batches...')
        generated_count = 0

        while generated_count < total_records:
            current_batch_size = min(batch_size, total_records - generated_count)
            movements_to_create = []

            for _ in range(current_batch_size):
                cat = random.choice(categories)
                lat, lng, loc = random.choice(sample_locations)
                amount = random.uniform(10.0, 10000.0)

                # Apply negative sign for expenses
                if cat.type == 'Expense':
                    amount = -amount

                # GIS Point: Longitude first, then Latitude (SRID 4326)
                gis_point = Point(lng, lat, srid=4326)

                movements_to_create.append(
                    Movement(
                        category=cat,
                        amount=amount,
                        location=gis_point,
                        description=f'Automated record in {loc}',
                        created_at=now - timedelta(seconds=random.randint(0, 31536000)),
                    )
                )

            with transaction.atomic():
                Movement.objects.bulk_create(movements_to_create)

            generated_count += current_batch_size
            self.stdout.write(f'Progress: {generated_count}/{total_records} records created.')

        self.stdout.write(self.style.SUCCESS(f'Successfully generated {total_records} records!'))
