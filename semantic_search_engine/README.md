# Semantic Search Engine

A powerful semantic search engine built with Django, Streamlit, and machine learning. This system uses advanced NLP techniques to find semantically similar documents rather than relying on simple keyword matching.

## 🌟 Features

- **Semantic Search**: Find documents based on meaning and context, not just keywords
- **Fast Retrieval**: Optimized with caching and embedding storage
- **Document Management**: Upload, manage, and organize documents easily
- **REST API**: Comprehensive REST API for integration with other applications
- **Search Analytics**: Track and analyze search queries and patterns
- **Production Ready**: Docker support and scalable architecture
- **User-Friendly Interface**: Streamlit-based web interface for easy interaction

## 📋 Technology Stack

- **Backend**: Django 4.2 + Django REST Framework
- **Frontend**: Streamlit for interactive UI
- **NLP/Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)
- **Machine Learning**: PyTorch
- **Caching**: Redis
- **Vector Database**: OpenSearch (optional)
- **Database**: SQLite (dev) / PostgreSQL (production)
- **Containerization**: Docker & Docker Compose
- **Deployment**: Gunicorn + Nginx (production)

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Docker & Docker Compose (optional)
- Redis (for caching)

### Development Setup (without Docker)

1. **Clone the repository**
   ```bash
   cd semantic_search_engine
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install backend dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

4. **Setup database**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser  # Create admin user
   ```

5. **Load sample documents**
   ```bash
   python manage.py ingest_documents ../data/sample_documents.json
   ```

6. **Run Django server**
   ```bash
   python manage.py runserver
   ```
   Backend will be available at `http://localhost:8000`

7. **In a new terminal, setup frontend**
   ```bash
   cd ui
   pip install -r requirements.txt
   streamlit run streamlit_app.py
   ```
   Frontend will be available at `http://localhost:8501`

### Docker Setup

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

2. **Access the application**
   - Backend API: `http://localhost:8000`
   - Frontend: `http://localhost:8501`
   - Django Admin: `http://localhost:8000/admin`

3. **Initialize data (in Docker)**
   ```bash
   docker-compose exec django python manage.py ingest_documents data/sample_documents.json
   ```

## 📚 API Documentation

### Document Endpoints

#### List Documents
```bash
GET /api/documents/
```

#### Create Document
```bash
POST /api/documents/
Content-Type: application/json

{
  "title": "Document Title",
  "content": "Document content...",
  "metadata": {
    "author": "Author Name",
    "category": "Category"
  }
}
```

#### Bulk Upload Documents
```bash
POST /api/documents/bulk_upload/
Content-Type: application/json

[
  {
    "title": "Title 1",
    "content": "Content 1",
    "metadata": {}
  },
  {
    "title": "Title 2",
    "content": "Content 2",
    "metadata": {}
  }
]
```

### Search Endpoints

#### Semantic Search
```bash
POST /api/search/semantic_search/
Content-Type: application/json

{
  "query": "Your search query",
  "top_k": 10,
  "threshold": 0.5
}
```

Response:
```json
{
  "query": "machine learning",
  "results": [
    {
      "id": 1,
      "title": "Introduction to Machine Learning",
      "content": "...",
      "metadata": {},
      "score": 0.8945,
      "created_at": "2024-01-15T10:30:00Z"
    },
    ...
  ],
  "count": 5,
  "execution_time": 0.123,
  "cached": false
}
```

#### Search History
```bash
GET /api/search/history/?limit=100
```

#### Clear Cache
```bash
POST /api/search/clear-cache/
```

## 🔧 Configuration

Create a `.env` file in the root directory:

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DATABASE_URL=sqlite:///db.sqlite3
REDIS_URL=redis://127.0.0.1:6379/1

OPENSEARCH_HOST=localhost
OPENSEARCH_PORT=9200

CORS_ALLOWED_ORIGINS=http://localhost:8501,http://localhost:3000

EMBEDDINGS_MODEL=all-MiniLM-L6-v2
```

## 📁 Project Structure

```
semantic_search_engine/
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── search_engine/          # Django project config
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── api/                    # Main API app
│   │   ├── models.py           # Document & SearchQuery models
│   │   ├── views.py            # API views
│   │   ├── serializers.py      # DRF serializers
│   │   ├── urls.py
│   │   ├── admin.py
│   │   ├── management/
│   │   │   └── commands/
│   │   │       └── ingest_documents.py
│   │   └── utils/
│   │       ├── embeddings.py   # Embedding generation
│   │       └── cache.py        # Caching utilities
│   └── staticfiles/
├── ui/
│   ├── streamlit_app.py        # Streamlit UI
│   └── requirements.txt
├── data/
│   └── sample_documents.json   # Sample data
├── docker-compose.yml
├── .env.example
└── README.md
```

## 🎯 Usage Examples

### 1. Upload Documents via API
```python
import requests

documents = [
    {
        "title": "First Document",
        "content": "This is the content of the first document...",
        "metadata": {"author": "John Doe"}
    }
]

response = requests.post(
    "http://localhost:8000/api/documents/bulk_upload/",
    json=documents
)
print(response.json())
```

### 2. Perform Semantic Search
```python
response = requests.post(
    "http://localhost:8000/api/search/semantic_search/",
    json={
        "query": "How does machine learning work?",
        "top_k": 5,
        "threshold": 0.5
    }
)

results = response.json()
for result in results['results']:
    print(f"{result['title']} (Score: {result['score']:.4f})")
```

### 3. Using Streamlit UI
- Navigate to `http://localhost:8501`
- Upload documents in the "Document Management" tab
- Search in the "Search" tab
- View analytics in "Search History" tab

## 🔍 How It Works

1. **Document Ingestion**: Documents are uploaded and stored in the database
2. **Embedding Generation**: Each document is converted to a semantic embedding using Sentence Transformers
3. **Query Processing**: User queries are also converted to embeddings
4. **Similarity Computation**: Cosine similarity is calculated between query and document embeddings
5. **Ranking & Filtering**: Results are ranked by similarity score and filtered by threshold
6. **Caching**: Results are cached for faster retrieval
7. **Analytics**: Search queries are logged for analytics

## 🚀 Performance Tips

- Use embedding models with appropriate size-accuracy trade-off (all-MiniLM-L6-v2 is recommended)
- Enable Redis caching for frequently asked queries
- Use OpenSearch for large-scale deployments (1M+ documents)
- Consider batch indexing for bulk document uploads
- Monitor execution time and adjust `top_k` based on needs

## 🔐 Security Considerations

- Change `SECRET_KEY` in production
- Set `DEBUG=False` in production
- Use environment variables for sensitive configuration
- Implement authentication for API endpoints in production
- Use HTTPS in production
- Implement rate limiting for public APIs
- Validate and sanitize all user inputs

## 📊 Monitoring & Analytics

The system tracks:
- Search queries and patterns
- Query execution times
- Number of results
- User IP addresses and user agents

This data can be viewed in:
- Django Admin: `http://localhost:8000/admin`
- Streamlit UI: "Search History" tab
- API endpoint: `GET /api/search/history/`

## 🤝 Contributing

Contributions are welcome! Please follow these steps:
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Troubleshooting

### Issue: "Cannot connect to backend"
- Ensure Django server is running on `http://localhost:8000`
- Check if Redis is running
- Verify network configuration

### Issue: Slow search results
- The first query may be slow (model loading)
- Check if caching is enabled
- Consider using smaller embedding models
- Increase Redis memory if available

### Issue: Out of memory errors
- Reduce batch size for bulk uploads
- Use smaller embedding models
- Increase system RAM
- Enable disk caching

## 📞 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Submit a pull request
- Contact the development team

## 🎓 Learning Resources

- [Sentence Transformers Documentation](https://www.sbert.net/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Semantic Search Guide](https://huggingface.co/blog/semantic-search)

## 🏆 Acknowledgments

- Built with Django and Streamlit
- Embeddings powered by Sentence Transformers
- Vector search enabled by OpenSearch
- Community contributions and feedback

---

**Last Updated**: April 2026
**Version**: 1.0.0
