#!/usr/bin/env bash
# Makefile-like script for common tasks
# Run with: bash setup.sh [command]

set -e

COMMAND=${1:-help}

help() {
    echo "Semantic Search Engine - Setup Helper"
    echo ""
    echo "Usage: bash setup.sh [command]"
    echo ""
    echo "Commands:"
    echo "  setup-dev         - Setup development environment"
    echo "  setup-docker      - Setup with Docker"
    echo "  clean             - Clean up all generated files"
    echo "  test              - Run tests"
    echo "  help              - Show this help message"
}

setup-dev() {
    echo "Setting up development environment..."
    
    # Create virtual environment
    python3 -m venv venv
    source venv/bin/activate
    
    # Install dependencies
    cd backend
    pip install -r requirements.txt
    
    # Setup database
    python manage.py migrate
    
    # Create superuser
    echo "Creating superuser..."
    python manage.py createsuperuser
    
    # Load sample data
    echo "Loading sample data..."
    python manage.py ingest_documents ../data/sample_documents.json
    
    echo "Development setup complete!"
    echo ""
    echo "To start the backend:"
    echo "  source venv/bin/activate"
    echo "  cd backend"
    echo "  python manage.py runserver"
    echo ""
    echo "To start the frontend (in another terminal):"
    echo "  source venv/bin/activate"
    echo "  cd ui"
    echo "  streamlit run streamlit_app.py"
}

setup-docker() {
    echo "Setting up with Docker..."
    docker-compose up --build
}

clean() {
    echo "Cleaning up..."
    rm -rf venv/
    find . -type d -name __pycache__ -exec rm -rf {} +
    find . -type f -name "*.pyc" -delete
    rm -f db.sqlite3
    rm -rf .pytest_cache/
    echo "Cleanup complete!"
}

case "$COMMAND" in
    setup-dev)
        setup-dev
        ;;
    setup-docker)
        setup-docker
        ;;
    clean)
        clean
        ;;
    help)
        help
        ;;
    *)
        echo "Unknown command: $COMMAND"
        help
        exit 1
        ;;
esac
