import json
import os
from django.core.management.base import BaseCommand
from api.models import Document
from api.utils.embeddings import EmbeddingsManager


class Command(BaseCommand):
    help = 'Ingest documents from a JSON file into the database'

    def add_arguments(self, parser):
        parser.add_argument(
            'file_path',
            type=str,
            help='Path to the JSON file containing documents'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing documents before ingesting'
        )

    def handle(self, *args, **options):
        file_path = options['file_path']
        clear = options.get('clear', False)

        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'File not found: {file_path}'))
            return

        if clear:
            count, _ = Document.objects.all().delete()
            self.stdout.write(self.style.SUCCESS(f'Cleared {count} existing documents'))

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            self.stdout.write(self.style.ERROR(f'Invalid JSON file: {e}'))
            return

        # Handle both list of documents and single document
        documents = data if isinstance(data, list) else [data]

        embeddings_manager = EmbeddingsManager()
        created_count = 0
        error_count = 0

        for doc_data in documents:
            try:
                # Validate required fields
                if 'title' not in doc_data or 'content' not in doc_data:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Skipping document: missing title or content'
                        )
                    )
                    error_count += 1
                    continue

                # Create document
                document = Document.objects.create(
                    title=doc_data['title'],
                    content=doc_data['content'],
                    metadata=doc_data.get('metadata', {})
                )

                # Generate embedding
                text_to_embed = f"{document.title} {document.content}"
                embedding = embeddings_manager.get_embedding(text_to_embed)
                document.embedding = embedding
                document.save()

                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created document: {document.title}')
                )

            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error creating document: {e}'))
                error_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'\nIngestion complete: {created_count} created, {error_count} errors'
            )
        )
