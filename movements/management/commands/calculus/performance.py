import functools
import time
from typing import Any, Callable

from django.db import connection
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


# Specific telemetry decorator for timing functions and logging query counts
def telemetry_timer(func: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        connection.queries_log.clear()

        start_time: float = time.perf_counter()
        result = func(*args, **kwargs)
        end_time: float = time.perf_counter()

        duration: float = end_time - start_time
        query_count: int = len(connection.queries)

        # Create table "pretty"
        table = Table(show_header=False, box=None)
        table.add_row('⏱️ [bold cyan]Duration:[/]', f'[yellow]{duration:.4f}s[/]')
        table.add_row('📊 [bold cyan]Queries:[/]', f'[magenta]{query_count}[/]')

        console.print(
            Panel(
                table,
                title=f'[bold green]Telemetry: {getattr(func, "__name__", "UNKNOWN").upper()}[/]',
                expand=False,
                border_style='bright_blue',
            )
        )
        return result

    return wrapper


"""
THIS PERFORMANCE CODE WAS MADE FOR CALCULATING TELEMETRY IN ANOTHER MODULES
AT THE MOMENT ISN'T BEING USED BUT CAN BE USEFUL IN FUTURES PROJETCS
"""
