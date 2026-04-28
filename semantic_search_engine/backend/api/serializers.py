from rest_framework import serializers
from .models import Document, SearchQuery


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ['id', 'title', 'content', 'metadata', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class DocumentListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ['id', 'title', 'created_at']
        read_only_fields = ['id', 'created_at']


class SearchQuerySerializer(serializers.ModelSerializer):
    class Meta:
        model = SearchQuery
        fields = ['id', 'query', 'results_count', 'execution_time', 'created_at']
        read_only_fields = ['id', 'created_at']


class SemanticSearchSerializer(serializers.Serializer):
    """
    Serializer for semantic search requests.
    """
    query = serializers.CharField(max_length=1000)
    top_k = serializers.IntegerField(default=10, min_value=1, max_value=100)
    threshold = serializers.FloatField(default=0.5, min_value=0.0, max_value=1.0)


class SearchResultSerializer(serializers.Serializer):
    """
    Serializer for search results.
    """
    id = serializers.IntegerField()
    title = serializers.CharField()
    content = serializers.CharField()
    metadata = serializers.JSONField()
    score = serializers.FloatField()
    created_at = serializers.DateTimeField()
