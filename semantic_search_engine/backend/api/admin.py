from django.contrib import admin
from .models import Document, SearchQuery

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'created_at', 'updated_at')
    search_fields = ('title', 'content')
    list_filter = ('created_at', 'updated_at')
    ordering = ('-created_at',)

@admin.register(SearchQuery)
class SearchQueryAdmin(admin.ModelAdmin):
    list_display = ('id', 'query', 'results_count', 'created_at')
    search_fields = ('query',)
    list_filter = ('created_at',)
    ordering = ('-created_at',)
