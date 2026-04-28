"""
URL Configuration for API
This file defines all API endpoints for the semantic search engine.

Available endpoints:
- /api/documents/ - CRUD operations for documents
- /api/documents/bulk_upload/ - Upload multiple documents
- /api/documents/clear_all/ - Clear all documents
- /api/search/semantic_search/ - Perform semantic search
- /api/search/search_history/ - Get search query history
- /api/search/clear-cache/ - Clear search results cache
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DocumentViewSet, SemanticSearchViewSet
from .views import SemanticSearchView
from django.urls import path
from django.urls import path
from .views import search_view


from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DocumentViewSet, search_view

router = DefaultRouter()
router.register(r'documents', DocumentViewSet, basename='document')

urlpatterns = [
    path("search/", search_view),        # ✅ your search API
    path("", include(router.urls)),     # ✅ documents API
    path("auth/", include("rest_framework.urls")),
]
