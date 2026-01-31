from django.contrib.gis.db import models


class Movement(models.Model):
    category = models.ForeignKey('categories.Category', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=255)
    location = models.PointField(srid=4326, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    objects: models.Manager = models.Manager()


"""
Represents a financial transaction with integrated PostGIS geographic data.
This model tracks monetary amounts linked to specific categories and
captures the physical location (Point) where the movement occurred
using the SRID 4326 (WGS 84) coordinate system.
"""
