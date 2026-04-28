from django.db import models
from django.contrib.postgres.fields import ArrayField


class Document(models.Model):
    """
    Model to store documents that will be indexed and searched.
    """
    title = models.CharField(max_length=500)
    content = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    embedding = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['updated_at']),
        ]
    
    def __str__(self):
        return self.title


class SearchQuery(models.Model):
    """
    Model to log search queries for analytics and optimization.
    """
    query = models.TextField()
    results_count = models.IntegerField(default=0)
    execution_time = models.FloatField(default=0.0)
    user_agent = models.CharField(max_length=500, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.query} - {self.results_count} results"
 
