from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from .utils.embeddings import EmbeddingsManager
from rest_framework import viewsets
from .models import Document
from api.serializers import DocumentSerializer
from rest_framework.views import APIView
from rest_framework.decorators import api_view

from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Document
from .utils.embeddings import EmbeddingsManager

@api_view(['POST'])
def search_view(request):
    query = request.data.get("query", "")

    query_embedding = EmbeddingsManager.get_embedding(query)

    documents = Document.objects.all()
    results = []

    for doc in documents:
        if doc.embedding:
            similarity = EmbeddingsManager.cosine_similarity(
                query_embedding,
                doc.embedding
            )

            results.append({
                "title": doc.title,
                "content": doc.content,
                "score": similarity
            })

    results = sorted(results, key=lambda x: x["score"], reverse=True)

    return Response({
        "query": query,
        "results": results[:5]
    })

class SemanticSearchView(APIView):
    def post(self, request):
        query = request.data.get("query")
        return Response({"message": f"You searched: {query}"})

class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer

class SemanticSearchViewSet(ViewSet):

    def search(self, request):
        query = request.data.get("query")

        # ✅ ADD THIS PART HERE
        embedding = EmbeddingsManager.get_embedding(query)

        if embedding is None:
            return Response({"error": "Embedding failed"}, status=500)

        # 👇 your existing logic continues
        # example:
        # results = your_search_logic(embedding)

        return Response({
            "query": query,
            "message": "Search working",
            # "results": results
        })