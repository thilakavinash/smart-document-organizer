from app.core.pipeline.models.enums import DocumentType


def test_document_type():
    assert DocumentType.AADHAAR.value == "aadhaar"