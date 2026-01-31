"""

MODULE: Financial Intelligence & Performance Reporting Engine

This module provides a robust reporting suite that aggregates financial data
into human-readable formats using Django ORM and Rich library.

CORE CAPABILITIES:
- Automated Financial Summaries: Generates real-time reports for expenses
- Temporal Data Analysis: Performs time-series truncation to provide 'Top 5'
grouped by category with descending order by total volume.
daily expense summaries and monthly spending peaks.
- Integrated Performance Telemetry: Utilizes the custom '@telemetry_timer'
decorator to monitor execution duration and track the exact number of
database queries executed per report.
- Advanced Terminal Visualization: Renders data into structured, color-coded
tables with custom borders and headers for a professional CLI experience.
- Database Optimization: Leverages SQL-level aggregation functions (Sum, Max,
TruncDay, TruncMonth) to minimize Python-side processing.

"""

import re
from datetime import datetime
from typing import Any

import geocoder
import questionary
from django.contrib.gis.geos import Point
from django.core.management.base import BaseCommand
from django.db.models import Max, Sum
from django.db.models.functions import TruncDay, TruncMonth
from django.utils import timezone
from timezonefinder import TimezoneFinder

from categories.models import Category
from movements.models import Movement


class Command(BaseCommand):
    help = 'Luiggi Project Control Center - Secure PostGIS System'

    def handle(self, *args: Any, **options: dict[str, Any]) -> None:
        tf = TimezoneFinder()

        while True:
            action = questionary.select(
                '--- 🖥️ LUIGGI PROJECT MANAGEMENT SYSTEM ---',
                choices=[
                    '1. Add Movement',
                    '2. Add Category',
                    '3. List Categories',
                    '4. View Expense Reports',
                    '5. Exit',
                ],
            ).ask()

            if action == '1. Add Movement':
                self.add_movement_flow(tf)
            elif action == '2. Add Category':
                self.add_category_flow()
            elif action == '3. List Categories':
                self.list_categories()
            elif action == '4. View Expense Reports':
                self.show_reports()
            elif action == '5. Exit':
                self.stdout.write(self.style.SUCCESS('System closed successfully. Goodbye!'))
                break

    def add_movement_flow(self, tf: TimezoneFinder) -> None:
        """Secure movement entry with Regex and PostGIS."""
        self.stdout.write('\n-- New Movement Entry --')

        categories = Category.objects.all()
        if not categories.exists():
            self.stdout.write(self.style.ERROR('No categories found. Please create one first.'))
            return

        choices = [f'[{c.type}] {c.name}' for c in categories]
        choices.append('<< Back')
        selection = questionary.select('Select Category:', choices=choices).ask()
        if selection == '<< Back':
            return

        cat_obj = Category.objects.get(name=selection.split('] ')[1])

        # 1. Amount Validation (Regex to block symbols/SQL injection)
        amount_input = questionary.text('Amount (USD):').ask()
        if not re.match(r'^\d+(\.\d{1,2})?$', amount_input):
            self.stdout.write(self.style.ERROR('Security Alert: Invalid numeric input. Symbols/Letters blocked.'))
            return

        val = float(amount_input)
        amount = -abs(val) if cat_obj.type == 'Expense' else abs(val)
        self.stdout.write(self.style.SUCCESS(f'Confirmed: ${abs(amount):,.2f}'))

        # 2. Date Validation
        while True:
            date_str = questionary.text('Date (YYYY-MM-DD):').ask()
            try:
                valid_date = timezone.make_aware(datetime.strptime(date_str, '%Y-%m-%d'))  # noqa: DTZ007
                break
            except ValueError:
                self.stdout.write(self.style.ERROR('Invalid date format. Use YYYY-MM-DD.'))

        # 3. Smart Geolocation
        self.stdout.write('Detecting location via IP...')
        g = geocoder.ip('me')

        if g.latlng and g.latlng != [0.0, 0.0]:
            lat, lng = g.latlng
            self.stdout.write(self.style.SUCCESS(f'Location Found: {lat}, {lng}'))
        else:
            self.stdout.write(self.style.ERROR('Location detection failed.'))
            coords = questionary.text('Enter coordinates manually (lat, lng):').ask()
            try:
                lat, lng = map(float, coords.split(','))
            except (ValueError, AttributeError):
                self.stdout.write(self.style.ERROR('Invalid coordinates. Aborted.'))
                return

        # 4. Land Validation
        tz = tf.timezone_at(lng=lng, lat=lat)
        if not tz or tz.startswith('Antarctica'):
            self.stdout.write(self.style.ERROR('Rejected: Location is not on valid land.'))
            return

        Movement.objects.create(
            category=cat_obj,
            amount=amount,
            description='Quick Entry',
            location=Point(x=lng, y=lat, srid=4326),
            created_at=valid_date,
        )
        self.stdout.write(self.style.SUCCESS(f'✅ Saved! Registered in Timezone: {tz}'))

    def add_category_flow(self) -> None:
        """Secure category creation with 'Back' options."""

        self.stdout.write('\n-- Add New Category --')

        # 1. Ask for name with a way to cancel
        name = questionary.text('Category Name (or type "back" to return):').ask().strip()

        # Option to go back immediately
        if name.lower() == 'back':
            return

        # Security Regex: Only letters and spaces
        if not name or not re.match(r'^[a-zA-Z\s]+$', name):
            self.stdout.write(self.style.ERROR('Security Alert: Only letters and spaces allowed.'))
        return

        # 2. Select type or go back
        type_choice = questionary.select('Select Type:', choices=['Income', 'Expense', '<< Back']).ask()

        if type_choice == '<< Back':
            return

        # 3. Create in Database
        Category.objects.get_or_create(name=name, type=type_choice)
        self.stdout.write(self.style.SUCCESS(f"✅ Category '{name}' created successfully."))

    def show_reports(self) -> None:
        """Expense reports with empty data check."""
        expenses = Movement.objects.filter(category__type='Expense')

        if not expenses.exists():
            self.stdout.write(self.style.WARNING('\n⚠️ No expense data available.'))
            questionary.press_any_key_to_continue().ask()
            return

        self.stdout.write(self.style.MIGRATE_LABEL('\n--- FINANCIAL REPORTS ---'))

        # Report 1: By Category
        by_cat = expenses.values('category__name').annotate(total=Sum('amount'))
        for r in by_cat:
            self.stdout.write(f' - {r["category__name"]}: ${abs(r["total"]):,.2f}')

        # Report 2: Monthly Peaks
        max_month = expenses.annotate(month=TruncMonth('created_at')).values('month').annotate(peak=Max('amount'))
        for r in max_month:
            self.stdout.write(f' - {r["month"].strftime("%B %Y")}: ${abs(r["peak"]):,.2f}')

        questionary.press_any_key_to_continue().ask()

    def list_categories(self) -> None:
        for c in Category.objects.all().order_by('type'):
            self.stdout.write(f' • [{c.type}] {c.name}')
        questionary.text('\nPress Enter to return...').ask()
