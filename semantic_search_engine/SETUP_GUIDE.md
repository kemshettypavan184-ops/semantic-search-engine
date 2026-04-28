# Semantic Search Engine - Setup Guide

## ⚡ Quick Start

### Option 1: Docker (Recommended)

```bash
# 1. Navigate to project root
cd semantic_search_engine

# 2. Start all services
docker-compose up --build

# 3. In another terminal, load sample data
docker-compose exec django python manage.py ingest_documents data/sample_documents.json

# 4. Access the application
# - Frontend (Streamlit): http://localhost:8501
# - Backend API: http://localhost:8000
# - Django Admin: http://localhost:8000/admin (username: admin, password: admin)
```

### Option 2: Local Development (Linux/macOS)

```bash
# 1. Navigate to project
cd semantic_search_engine

# 2. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install backend dependencies
cd backend
pip install -r requirements.txt

# 4. Setup database and create admin user
python manage.py migrate
python manage.py createsuperuser

# 5. Load sample data
python manage.py ingest_documents ../data/sample_documents.json

# 6. Run Django server in one terminal
python manage.py runserver

# 7. In another terminal, setup and run Streamlit frontend
cd ../ui
pip install -r requirements.txt
streamlit run streamlit_app.py

# Access:
# - Frontend: http://localhost:8501
# - Backend: http://localhost:8000
```

### Option 2: Local Development (Windows)

```bash
# 1. Navigate to project
cd semantic_search_engine

# 2. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install backend dependencies
cd backend
pip install -r requirements.txt

# 4. Setup database and create admin user
python manage.py migrate
python manage.py createsuperuser

# 5. Load sample data
python manage.py ingest_documents ..\data\sample_documents.json

# 6. Run Django server in one terminal
python manage.py runserver

# 7. In another terminal, setup and run Streamlit frontend
cd ..\ui
pip install -r requirements.txt
streamlit run streamlit_app.py

# Access:
# - Frontend: http://localhost:8501
# - Backend: http://localhost:8000
```

## 📋 Prerequisites

### For Docker Setup
- Docker (version 20.10+)
- Docker Compose (version 1.29+)
- 4GB RAM minimum, 8GB recommended

### For Local Development
- Python 3.9+
- pip or conda
- Redis (for caching, optional but recommended)
- 2GB RAM minimum

## 🏗️ Project Architecture

```
Backend (Django):
├── REST API endpoints for document management and search
├── Semantic search using embeddings
├── Caching with Redis
├── PostgreSQL database (production)
└── SQLite (development)

Frontend (Streamlit):
├── Search interface
├── Document management UI
├── Search history and analytics
└── Real-time results display

Services (Docker):
├── Django + Gunicorn
├── Streamlit
├── PostgreSQL
├── Redis
└── OpenSearch (optional)
```

## 🔗 API Endpoints Reference

### Documents
- `GET /api/documents/` - List all documents
- `POST /api/documents/` - Create document
- `POST /api/documents/bulk_upload/` - Upload multiple documents
- `DELETE /api/documents/clear_all/` - Delete all documents

### Search
- `POST /api/search/semantic_search/` - Perform semantic search
- `GET /api/search/history/` - View search history
- `POST /api/search/clear-cache/` - Clear search cache

## 📝 Example API Calls

### Search Example
```bash
curl -X POST http://localhost:8000/api/search/semantic_search/ \
  -H "Content-Type: application/json" \
  -d '{
    "query": "machine learning algorithms",
    "top_k": 10,
    "threshold": 0.5
  }'
```

### Upload Documents Example
```bash
curl -X POST http://localhost:8000/api/documents/bulk_upload/ \
  -H "Content-Type: application/json" \
  -d '[
    {
      "title": "Document Title",
      "content": "Document content here...",
      "metadata": {"author": "Author Name"}
    }
  ]'
```

## 🔐 Initial Setup

### Create Admin User
```bash
# Using Django management command
python manage.py createsuperuser

# Follow the prompts to enter:
# - Username
# - Email
# - Password
```

### Load Sample Data
```bash
# From backend directory
python manage.py ingest_documents ../data/sample_documents.json
```

### Generate Sample Documents
The `data/sample_documents.json` contains 8 sample documents about:
- Machine Learning fundamentals
- Deep Learning
- Natural Language Processing
- Computer Vision
- Data preprocessing
- Model evaluation
- Feature engineering
- Distributed ML systems

## ⚙️ Configuration

### Environment Variables (.env file)

Key variables to configure:
```env
# Django
SECRET_KEY=your-secret-key
DEBUG=True

# Database
DATABASE_URL=sqlite:///db.sqlite3  # or PostgreSQL URL

# Redis
REDIS_URL=redis://localhost:6379/1

# Embeddings
EMBEDDINGS_MODEL=all-MiniLM-L6-v2

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:8501,http://localhost:3000
```

## 🚀 Common Tasks

### Add Documents via UI
1. Open http://localhost:8501
2. Go to "Document Management" tab
3. Use "Upload Document" to add single documents
4. Use "Bulk Upload" to upload JSON files

### Perform Searches
1. Go to "Search" tab
2. Enter your search query
3. Adjust "Number of results" and "Similarity threshold" if needed
4. Click "Search"

### View Analytics
1. Go to "Search History" tab
2. View search patterns and performance metrics
3. Clear cache if needed

### Access Django Admin
1. Navigate to http://localhost:8000/admin
2. Login with your admin credentials
3. Manage documents and view search queries

## 🔧 Troubleshooting

### Issue: "Cannot connect to backend"
**Solution**: Ensure Django server is running
```bash
cd backend
python manage.py runserver
```

### Issue: Slow embeddings generation
**Solution**: First query is slower (model loading). Use a faster model:
```env
EMBEDDINGS_MODEL=all-MiniLM-L6-v2  # Lightweight (recommended)
# vs
EMBEDDINGS_MODEL=all-mpnet-base-v2  # More accurate but slower
```

### Issue: Redis connection error
**Solution**: Start Redis service
- Linux/macOS: `redis-server`
- Windows: Download and run Redis for Windows
- Or use Docker: `docker run -d -p 6379:6379 redis`

### Issue: Out of memory
**Solution**: 
1. Reduce document batch size
2. Use smaller models
3. Clear cache: `curl -X POST http://localhost:8000/api/search/clear-cache/`

## 📚 Documentation Files

- `README.md` - Complete project documentation
- `SETUP_GUIDE.md` - This setup guide
- `.env.example` - Environment variables template
- `docker-compose.yml` - Docker services configuration

## 🆘 Support & Resources

- **Django Documentation**: https://docs.djangoproject.com/
- **Streamlit Docs**: https://docs.streamlit.io/
- **Sentence Transformers**: https://www.sbert.net/
- **REST Framework**: https://www.django-rest-framework.org/

## ✅ Verification Checklist

After setup, verify:
- [ ] Backend running on http://localhost:8000
- [ ] Frontend running on http://localhost:8501
- [ ] Can access http://localhost:8000/api/documents/
- [ ] Django admin accessible at http://localhost:8000/admin
- [ ] Can perform search query
- [ ] Sample documents loaded
- [ ] Redis is running (if using cache)

## 🎯 Next Steps

1. **Upload Your Documents**: Use the UI to add your own documents
2. **Test Search**: Perform searches to verify semantic matching
3. **Monitor Performance**: Check search history and execution times
4. **Customize Models**: Try different embedding models for your use case
5. **Deploy**: Follow production deployment guide for cloud hosting

---

**Version**: 1.0.0
**Last Updated**: April 2026
