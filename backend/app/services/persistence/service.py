"""
DOCUMENTIQ

Persistence Service
"""

from datetime import datetime

from sqlalchemy.orm import Session

from app.models.document import Document


class PersistenceService:

    def save(
        self,
        context,
        db: Session,
    ):
        print("\n========== PERSISTENCE ==========")
        print("Saving document...")

        gemini = context.artifacts.gemini
        ocr = context.artifacts.ocr
        organization = context.artifacts.organization

        print("\n===== PERSISTENCE DEBUG =====")
        print("Organization object :", organization)
        print("Destination to save :", repr(organization.destination if organization else None))
        print("=============================\n")

        fields = gemini.fields if gemini else {}

        print("===== FIELDS TO SAVE =====")
        print(fields)

        document = Document(

            original_filename=context.document.filename,

            new_filename=organization.filename if organization else context.document.filename,

            document_type=(
                        gemini.document_type.lower().strip()
                        if gemini and gemini.document_type
                        else "unclassified"
                        ),

            person_name=fields.get("person_name"),

            aadhaar_number=fields.get("aadhaar_number"),

            pan_number=fields.get("pan_number"),

            passport_number=fields.get("passport_number"),

            account_number=fields.get("account_number"),

            bill_number=fields.get("bill_number"),

            bank_name=fields.get("bank_name"),

            due_date=fields.get("due_date"),

            organization=fields.get("organization"),

            address=fields.get("address"),

            folder_location=organization.destination if organization else "",

            extracted_text=ocr.full_text if ocr else "",

            confidence_score=gemini.confidence if gemini else 0,

            ocr_confidence=ocr.confidence if ocr else 0,

            is_duplicate=False,

            llm_used=gemini is not None,

            llm_provider="gemini" if gemini else "",

            llm_confidence=gemini.confidence if gemini else 0,

            final_confidence=gemini.confidence if gemini else 0,

            classification_changed=False,

            processed_date=datetime.utcnow(),

        )

        db.add(document)

        print("Calling commit...")

        db.commit()

        print("Commit successful")

        db.refresh(document)

        print("Document ID:", document.id)
        print("========== END PERSISTENCE ==========\n")

        return document