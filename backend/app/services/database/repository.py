"""
DOCUMENTIQ

Document Repository
"""

import json

from .sqlite import get_connection
from .models import DocumentRecord


class DocumentRepository:

    def save(
        self,
        record: DocumentRecord,
    ):

        conn = get_connection()

        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO documents
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record.document_id,
                record.filename,
                record.document_type,
                record.folder,
                record.summary,
                json.dumps(record.fields),
                json.dumps(record.tags),
                record.embedding_path,
                record.created_at,
            ),
        )

        conn.commit()

        conn.close()