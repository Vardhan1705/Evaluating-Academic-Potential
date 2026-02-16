from django.db import models
import uuid


class Job(models.Model):
    """Background training job record."""
    JOB_STATUS = (
        ('queued', 'Queued'),
        ('running', 'Running'),
        ('done', 'Done'),
        ('failed', 'Failed'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    status = models.CharField(max_length=16, choices=JOB_STATUS, default='queued')
    progress = models.IntegerField(default=0)
    dataset_name = models.CharField(max_length=255, blank=True, null=True)
    label_column = models.CharField(max_length=128, blank=True, null=True)
    result = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(blank=True, null=True)
    finished_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Job {self.id} - {self.status}'
