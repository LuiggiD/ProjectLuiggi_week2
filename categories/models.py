from django.contrib.gis.db import models


class Category(models.Model):
    """
    Model to classify movements into Income or Expenses.
    """

    # Using a simple CharField for the type logic used in setup_test_data.py
    TYPE_CHOICES = [
        ('Income', 'Income'),
        ('Expense', 'Expense'),
    ]
    objects: models.Manager = models.Manager()
    name = models.CharField(max_length=100, unique=True)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='Expense')

    # Optional: adds a timestamp for better record keeping
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self) -> str:
        return f'{self.name} ({self.type})'
