from django.db import models


class Analysis(models.Model):
    resume_name = models.CharField(max_length=255)
    job_description = models.TextField()
    match_score = models.FloatField()
    result = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
