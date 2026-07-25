"""
DOCUMENTIQ

Database Service
"""

from datetime import datetime

from .models import DocumentRecord
from .repository import DocumentRepository


class DatabaseService:

    def __init__(self):

        self.repo = DocumentRepository()

    def save_document(
        self,
        context,
    ):

        gemini = context.artifacts.gemini

        organization = context.artifacts.organization

        record = DocumentRecord(

            document_id=context.document.document_id,

            filename=organization.filename,

            document_type=gemini.document_type,

            folder=organization.folder,

            summary=gemini.summary,

            fields=gemini.fields,

            tags=gemini.tags,

            embedding_path=None,

            created_at=datetime.utcnow().isoformat(),

        )

        self.repo.save(record)