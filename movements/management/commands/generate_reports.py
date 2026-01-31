"""
Financial Reporting Engine with Performance Telemetry.

This module generates comprehensive expense reports using Django ORM aggregations.
It features:

1. Category-based summaries: Groups expenses by category and calculates totals.
2. Temporal analysis: Breaks down spending by day and month using database truncation.
3. Performance Monitoring: Uses a custom '@telemetry_timer' decorator to measure
execution time and database query counts for optimization.
4. Rich Visuals: Renders data into aesthetic, color-coded tables for the terminal.

"""

from typing import Any

from django.core.management.base import BaseCommand
from django.db.models import Max, Sum
from django.db.models.functions import TruncDay, TruncMonth
from rich.console import Console
from rich.table import Table

from movements.models import Movement

from .calculus.performance import telemetry_timer

console = Console()


class Command(BaseCommand):
    help = 'Displays financial reports with enhanced Pretty Print tables'

    def handle(self, *args: Any, **options: Any) -> None:
        self.run_all_reports()

    @telemetry_timer
    def run_all_reports(self) -> None:
        self.report_expenses_by_category()
        self.report_expenses_by_day()
        self.report_expenses_by_month()
        self.report_highest_expense_by_month()

    def report_expenses_by_category(self) -> None:
        table = Table(title='📊 Expenses by Category', header_style='bold magenta', border_style='cyan')
        table.add_column('Category Name', style='dim')
        table.add_column('Total Accumulated', justify='right', style='green')

        data = Movement.objects.values('category__name').annotate(total=Sum('amount')).order_by('-total')

        for item in data:
            table.add_row(str(item['category__name']), f'${item["total"]:,.2f}')

        console.print(table)

    def report_expenses_by_day(self) -> None:
        table = Table(title='📅 Expenses by Day (Top 5)', header_style='bold blue', border_style='blue')
        table.add_column('Date', justify='center')
        table.add_column('Daily Total', justify='right', style='bold yellow')

        data = (
            Movement.objects.annotate(day=TruncDay('created_at'))
            .values('day')
            .annotate(total=Sum('amount'))
            .order_by('-day')[:5]
        )

        for item in data:
            table.add_row(item['day'].strftime('%Y-%m-%d'), f'${item["total"]:,.2f}')

        console.print(table)

    def report_expenses_by_month(self) -> None:
        table = Table(title='🗓️ Expenses by Month', header_style='bold green', border_style='green')
        table.add_column('Period')
        table.add_column('Monthly Sum', justify='right', style='bold white')

        data = (
            Movement.objects.annotate(month=TruncMonth('created_at'))
            .values('month')
            .annotate(total=Sum('amount'))
            .order_by('-month')
        )

        for item in data:
            table.add_row(item['month'].strftime('%B %Y'), f'${item["total"]:,.2f}')

        console.print(table)

    def report_highest_expense_by_month(self) -> None:
        table = Table(title='🚀 Highest Individual Expense per Month', header_style='bold red', border_style='red')
        table.add_column('Month')
        table.add_column('Max Transaction', justify='right', style='bold red')

        data = (
            Movement.objects.annotate(month=TruncMonth('created_at'))
            .values('month')
            .annotate(max_val=Max('amount'))
            .order_by('-month')
        )

        for item in data:
            table.add_row(item['month'].strftime('%B %Y'), f'${item["max_val"]:,.2f}')

        console.print(table)
