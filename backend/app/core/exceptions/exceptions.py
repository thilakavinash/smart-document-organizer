"""
DOCUMENTIQ Exceptions

Custom exceptions used throughout the processing pipeline.
"""


class PipelineException(Exception):
    """Base pipeline exception."""


class ImageProcessingException(PipelineException):
    """Raised by image processing."""


class PDFExtractionException(PipelineException):
    """Raised during native PDF extraction."""


class OCRException(PipelineException):
    """Raised by OCR engines."""


class MetadataException(PipelineException):
    """Raised by metadata detection."""


class ClassificationException(PipelineException):
    """Raised during AI classification."""


class ValidationException(PipelineException):
    """Raised during validation."""


class GeminiException(PipelineException):
    """Raised by Gemini fallback."""