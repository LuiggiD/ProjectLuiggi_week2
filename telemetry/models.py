import uuid
from typing import Self

from django.contrib.gis.db import models
from django.db.models import Func


class Uuid(Func):
    """Custom function for uuidv7 support if needed."""

    function = 'uuidv7'


class Now(Func):
    """Custom function for database-level NOW."""

    function = 'NOW'


class Telemetry(models.Model):
    """
    Model to store hardware telemetry and geospatial points.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device_id = models.BigIntegerField()
    position = models.JSONField(default=dict)  # Stores raw coordinate data
    payload = models.JSONField(default=dict)  # Stores extra sensor data
    sensors = models.JSONField(default=dict)  # Stores hardware states

    # Geospatial point for optimized queries
    point_gis = models.PointField(srid=4326, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = True  # Set to True to allow Django to create the table
        db_table = 'telemetry'

    def __str__(self: Self) -> str:
        return f'telemetry.Telemetry(id={self.id}, device_id={self.device_id})'
