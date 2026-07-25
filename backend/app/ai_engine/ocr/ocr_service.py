"""
OCR Service
-----------
Extracts text from PDFs, images, and DOCX files.

PDF strategy:
  1. Try pdfplumber (fast, works for text-based PDFs)
  2. If little/no text found -> rasterize pages with PyMuPDF and run OCR (scanned PDFs)
  3. Fallback: pdfplumber page.to_image at 300 DPI
  4. Last resort: raw JPEG extraction from PDF bytes

Image strategy:
  1. Tesseract by default (lightweight, no extra setup beyond the Tesseract binary)
  2. EasyOCR if USE_EASYOCR=true in .env (heavier, more accurate on noisy scans)

DOCX strategy:
  python-docx paragraph + table text extraction (no OCR needed)
"""
import io
from pathlib import Path

import pdfplumber
import fitz  # PyMuPDF
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
from PIL import Image, ImageOps, ImageEnhance, ImageFilter
from docx import Document as DocxDocument
import re
from app.config import settings
import logging
from app.ai_engine.llm.providers import get_provider
from app.ai_engine.llm.request_manager import llm_request_manager

logger = logging.getLogger(__name__)
_easyocr_reader = None
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass


def _get_easyocr_reader():
    """Lazily load EasyOCR only if enabled and installed."""
    global _easyocr_reader
    if _easyocr_reader is None:
        try:
            import easyocr
            _easyocr_reader = easyocr.Reader(["en"], gpu=False)
        except ImportError:
            return None
    return _easyocr_reader


def _ocr_pass(image: Image.Image, lang: str, psm: int = 3) -> tuple[list[str], list[int], float]:
    """Run one Tesseract pass; return (words, confs, avg_conf)."""
    data = pytesseract.image_to_data(
        image,
        config=f"--psm {psm} --oem 3 -l {lang}",
        output_type=pytesseract.Output.DICT,
    )
    words = [t for t in data["text"] if t.strip()]
    confs = [int(c) for c, t in zip(data["conf"], data["text"])
             if t.strip() and int(c) >= 0]
    avg_conf = (sum(confs) / len(confs) / 100.0) if confs else 0.0
    return words, confs, avg_conf


def _ocr_image(image: Image.Image, lang: str = "eng") -> tuple[str, float]:
    """
    Extract text from a PIL image.

    Pipeline:
    1. EasyOCR path (if USE_EASYOCR=true)
    2. Preprocess: exif_transpose, resize/sharpen if small
    3. PSM 3 baseline
    4. Rotation correction (only when baseline confidence is poor):
         - Brute-force all three non-identity angles (90, 180, 270°)
         - Keep whichever gives best OCR confidence, but only if it beats
           the baseline by > 0.25 — avoids flipping correctly-oriented but
           genuinely low-quality images
         - Why not OSD? OSD's orientation_conf is systematically < 2 on
           sparse-text documents (ID cards, receipts with large blank margins)
           — exactly the documents that most need rotation correction. The old
           5.0 threshold silently rejected correct answers on real Aadhaar
           cards and insurance forms confirmed in the manual audit.
    5. PSM 6 fallback if final word count still near-zero:
         - Recovers legible documents on busy/textured backgrounds where PSM 3's
           layout segmenter gives up entirely (confirmed on Bharat Gas, UPPCL,
           HESCOM, Mathru Indane receipts in manual audit)
         - Gated on "found strictly more words" so blank images stay empty
    """
    if settings.USE_EASYOCR:
        reader = _get_easyocr_reader()
        if reader is not None:
            import numpy as np
            results = reader.readtext(np.array(image))
            if not results:
                return "", 0.0
            texts = [r[1] for r in results]
            confidences = [r[2] for r in results]
            return "\n".join(texts), sum(confidences) / len(confidences)

    if image.mode != "RGB":
        image = image.convert("RGB")

    image = ImageOps.exif_transpose(image)

    w, h = image.size
    if w < 800:
        image = ImageEnhance.Contrast(image).enhance(1.5)
        image = image.filter(ImageFilter.SHARPEN)
        scale = 1000 / w
        image = image.resize((int(w * scale), int(h * scale)), Image.LANCZOS)

    # --- Step 3: PSM 3 baseline ---
    words, confs, avg_conf = _ocr_pass(image, lang, psm=3)
    best_image = image
    best_words = words
    best_confs = confs
    best_conf = avg_conf

    # --- Step 4: Rotation correction ---
    ROTATION_TRIGGER = 0.35   # only try rotation when baseline confidence is this poor
    ROTATION_MARGIN  = 0.25   # candidate must beat baseline by this margin to be applied

    if best_conf < ROTATION_TRIGGER:
        for angle in (90, 180, 270):
            candidate = image.rotate(angle, expand=True)
            c_words, c_confs, c_conf = _ocr_pass(candidate, lang, psm=3)
            if c_conf > best_conf + ROTATION_MARGIN:
                best_conf = c_conf
                best_image = candidate
                best_words = c_words
                best_confs = c_confs

    words = best_words
    confs = best_confs
# --- Step 5: Run fallback passes and COMBINE their text ---
    # Confidence/word-count are unreliable gates here: a busy-background photo
    # can produce a SHORT, high-confidence word list (large isolated background
    # fragments) while completely missing the dense, small, faded receipt text
    # that has the actual keywords. Picking "one best pass" by confidence can
    # silently discard the pass that caught the real content. Instead, always
    # run both PSM 6 variants and merge everything — keyword search downstream
    # benefits from any pass that got it right, and noise is filtered by
    # classifier-level guards (structural-context checks, negative keywords).
    # Step 5: extra passes only when baseline word count is low.
    # Running two full OCR passes on every image was doubling OCR time
    # for the ~70% of documents that already have enough text from PSM-3.
    if len(words) < 30:
        fb_words, fb_confs, fb_conf = _ocr_pass(best_image, lang, psm=6)

        enhanced = ImageEnhance.Contrast(best_image).enhance(1.5)
        enhanced = enhanced.filter(ImageFilter.SHARPEN)
        enh_words, enh_confs, enh_conf = _ocr_pass(enhanced, lang, psm=6)

        words = words + fb_words + enh_words
        confs = confs + fb_confs + enh_confs
        best_conf = max(best_conf, fb_conf, enh_conf)

    text = " ".join(words)
    avg_conf_final = (sum(confs) / len(confs) / 100.0) if confs else 0.0
    return text, avg_conf_final


def _extract_pdf(path: Path, lang: str = "eng", keep_images: bool = False):
    """Extract text from PDF: native text first, OCR fallback for scanned pages.

    keep_images=True additionally returns the PIL images that were rendered
    while OCR-ing scanned pages, so callers (e.g. the vision fallback) can
    reuse them instead of re-rasterizing the PDF from scratch.
    """
    text_parts = []
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                text_parts.append(page_text)
    except Exception:
        pass

    combined = "\n".join(text_parts).strip()

    _WATERMARK_TOKENS = {
        "scanned", "camscanner", "scanner", "adobe", "created",
        "with", "using", "free", "version", "app", "page",
    }
    def _is_useful_text(text: str) -> bool:
        words = text.lower().split()
        real_words = [w for w in words if len(w) > 4 and w not in _WATERMARK_TOKENS]
        return len(real_words) >= 3

    if len(combined) >= 50 and _is_useful_text(combined):
        if keep_images:
            return combined, 1.0, []
        return combined, 1.0

    ocr_text_parts = []
    confidences = []
    rendered_images = [] if keep_images else None

    try:
        doc = fitz.open(path)
        for page in doc:
            pix = page.get_pixmap(dpi=100)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            page_text, conf = _ocr_image(img, lang=lang)
            if page_text.strip():
                ocr_text_parts.append(page_text)
                confidences.append(conf)
                if keep_images:
                    rendered_images.append(img)
            else:
                pix2 = page.get_pixmap(dpi=200)
                img2 = Image.open(io.BytesIO(pix2.tobytes("png")))
                page_text2, conf2 = _ocr_image(img2, lang=lang)
                ocr_text_parts.append(page_text2)
                confidences.append(conf2)
                if keep_images:
                    rendered_images.append(img2)
        doc.close()
    except Exception:
        pass

    if not any(t.strip() for t in ocr_text_parts):
        try:
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    img = page.to_image(resolution=300).original
                    page_text, conf = _ocr_image(img, lang=lang)
                    ocr_text_parts.append(page_text)
                    confidences.append(conf)
                    if keep_images:
                        rendered_images.append(img)
        except Exception:
            pass

    if not any(t.strip() for t in ocr_text_parts):
        try:
            raw = path.read_bytes()
            start = raw.find(b'\xff\xd8\xff')
            if start != -1:
                end = raw.rfind(b'\xff\xd9')
                if end != -1:
                    jpeg_bytes = raw[start:end + 2]
                    img = Image.open(io.BytesIO(jpeg_bytes))
                    page_text, conf = _ocr_image(img, lang=lang)
                    ocr_text_parts.append(page_text)
                    confidences.append(conf)
                    if keep_images:
                        rendered_images.append(img)
        except Exception:
            pass

    final_text = "\n".join(ocr_text_parts).strip()
    avg_conf = sum(confidences) / len(confidences) if confidences else 0.0

    if keep_images:
        return final_text or combined, avg_conf, rendered_images
    return final_text or combined, avg_conf


def _extract_image(path: Path, lang: str = "eng") -> tuple[str, float]:
    try:
        image = Image.open(path)
        image = ImageOps.exif_transpose(image)
        if image.mode not in ("RGB", "L"):
            image = image.convert("RGB")
        return _ocr_image(image, lang=lang)
    except Exception:
        return "", 0.0


def _extract_docx(path: Path) -> tuple[str, float]:
    doc = DocxDocument(str(path))
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    parts.append(cell.text)
    return "\n".join(parts), 1.0


def extract_text(file_path: str, lang: str = "eng", return_images: bool = False) -> dict:
    path = Path(file_path)
    suffix = path.suffix.lower()
    images = []

    try:
        if suffix == ".pdf":
            if return_images:
                text, confidence, images = _extract_pdf(path, lang=lang, keep_images=True)
            else:
                text, confidence = _extract_pdf(path, lang=lang)
        elif suffix in (".jpg", ".jpeg", ".png", ".tiff", ".tif",
                        ".bmp", ".webp", ".heic", ".heif", ".gif"):
            text, confidence = _extract_image(path, lang=lang)
            if return_images:
                try:
                    images = [Image.open(path)]
                except Exception:
                    images = []
        elif suffix == ".docx":
            text, confidence = _extract_docx(path)
        else:
            try:
                text, confidence = _extract_image(path, lang=lang)
                if return_images:
                    try:
                        images = [Image.open(path)]
                    except Exception:
                        images = []
            except Exception:
                return {"text": "", "confidence": 0.0, "error": f"Unsupported: {suffix}"}

        result = {"text": text.strip(), "confidence": round(float(confidence), 3)}
        if return_images:
            result["rendered_images"] = images
        return result
    except Exception as exc:
        return {"text": "", "confidence": 0.0, "error": str(exc)}
    
def _rasterize_pdf_pages(path: Path, dpi: int = 150) -> list:
    """Rasterize PDF pages to PIL images only — no OCR. Last-resort helper for
    the vision fallback when no OCR-time rendered images are available."""
    images = []
    try:
        doc = fitz.open(path)
        for page in doc:
            pix = page.get_pixmap(dpi=dpi)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            images.append(img)
        doc.close()
    except Exception:
        pass
    return images

def _run_vision_fallback(file_path: str, ocr_result: dict, lang: str = "eng") -> dict:
    """
    Vision LLM fallback — final step in the pipeline, after rule-based
    classification and the text-LLM fallback have both already run.

    Reuses request-handling config from the existing LLM Request Manager
    settings (LLM_TIMEOUT_SECONDS, LLM_MAX_CONCURRENT_REQUESTS,
    LLM_MAX_RETRIES, LLM_RETRY_BACKOFF_BASE_SECONDS,
    LLM_RETRY_BACKOFF_MAX_SECONDS) rather than duplicating them under a
    Vision-specific name — no technical reason for Vision calls to behave
    differently from text LLM calls in this respect.

    Image resolution order:
      1. ocr_result["rendered_images"] - images already rasterized during
         OCR (cached from extract_text(..., return_images=True)). No
         re-rendering, no duplicate OCR.
      2. Last resort only: _rasterize_pdf_pages() (render-only, never OCR)
         for PDFs, or a plain Image.open() for image files, when no cached
         images were provided.

    If no images can be resolved by either path, the provider is never
    called and an empty result is returned - "image bytes are available"
    is enforced here as the actual gate on making the call.
    """
    images = ocr_result.get("rendered_images")

    if not images:
        path = Path(file_path)
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            images = _rasterize_pdf_pages(path)          # render-only, no OCR
        elif suffix in (".jpg", ".jpeg", ".png", ".tiff", ".tif",
                        ".bmp", ".webp", ".heic", ".heif", ".gif"):
            try:
                images = [Image.open(path)]
            except Exception:
                images = []
        else:
            images = []

    if not images:
        return {"text": "", "confidence": 0.0, "error": "No images available for vision fallback"}

    return _call_vision_provider(images, lang=lang)

_MAX_VISION_PROMPT_CHARS = 500  # vision prompt is just instructions, no OCR text embedded

_VISION_PROMPT = """You are a document text extraction assistant. You will be given one or
more images of a single document (a scanned page, photo, or PDF page that
standard OCR failed to read reliably).

Transcribe ALL visible text from the image(s) as accurately as possible,
preserving the original reading order (top to bottom, left to right).
Include names, numbers, dates, addresses, and any other text exactly as
they appear. Do not summarize, interpret, or omit anything - a downstream
system will classify and extract fields from your transcription, so
completeness matters more than tidiness.

Respond with ONLY the transcribed text - no preamble, no markdown, no
commentary, no explanation of what the document is."""


def _call_vision_provider(images: list, lang: str = "eng") -> dict:
    """
    Calls the configured Vision provider through the same shared
    llm_request_manager used by the text LLM fallback (see
    llm_classifier.classify_with_llm) - same concurrency cap, retry/backoff,
    rate-limit monitoring, and logging, since it's a process-wide singleton
    reused here rather than a parallel path.

    Returns {"text": ..., "source": "vision"} on success, or
    {"text": "", "source": "vision"} if Vision is disabled, misconfigured,
    unreachable, or returns nothing usable. Never raises - callers keep the
    existing OCR result rather than erroring out, matching
    classify_with_llm()'s contract.

    Deliberately does NOT return a confidence value: Vision transcription
    has no natural self-reported confidence the way JSON-based
    classification does, so none is invented. The caller
    (extract_with_fallback) decides whether Vision's text is an improvement
    by running it through the existing rule-based classifier and comparing
    THAT confidence - never a confidence attributed to Vision itself.
    """
    if not settings.LLM_VISION_ENABLED:
        return {"text": "", "source": "vision"}

    if not images:
        return {"text": "", "source": "vision"}

    provider = get_provider(settings.LLM_VISION_PROVIDER)
    if provider is None:
        return {"text": "", "source": "vision"}

    if not hasattr(provider, "call_with_images"):
        logger.warning(
            "Vision provider '%s' has no call_with_images() implementation, skipping vision fallback",
            settings.LLM_VISION_PROVIDER,
        )
        return {"text": "", "source": "vision"}

    try:
        raw_response = llm_request_manager.submit(
            lambda: provider.call_with_images(
                prompt=_VISION_PROMPT,
                images=images,
                model=settings.LLM_VISION_MODEL,
                api_key=settings.LLM_VISION_API_KEY,
                timeout=settings.LLM_TIMEOUT_SECONDS,
            ),
            provider=settings.LLM_VISION_PROVIDER,
            model=settings.LLM_VISION_MODEL,
        )
    except Exception as exc:
        logger.warning(
            "Vision provider '%s' call failed, falling back to existing OCR result: %s",
            settings.LLM_VISION_PROVIDER, exc,
        )
        return {"text": "", "source": "vision"}

    text = (raw_response or "").strip()
    return {"text": text, "source": "vision"}

def extract_with_fallback(file_path: str, confidence_threshold: float = 0.35) -> dict:
    from app.ai_engine.classification.classifier import classify
    from app.ai_engine.ner.extractor import extract_metadata
    from app.ai_engine.llm.llm_classifier import maybe_apply_llm_fallback

    result_eng = extract_text(file_path, lang="eng", return_images=True)
    text_eng = result_eng.get("text", "")
    conf_eng = result_eng.get("confidence", 0.0)

    classification_eng = classify(text_eng)
    metadata_eng = extract_metadata(text_eng)

    # Gate: only pay for multilingual OCR when eng pass is genuinely ambiguous.
    # `not any(metadata_eng.values())` fired on almost every file because NER
    # returns all-None for normal typed documents — that was the main budget killer.
    word_count_eng = len(text_eng.split())
    needs_fallback = (
        classification_eng["document_type"] == "Unclassified"
        and classification_eng["confidence"] < confidence_threshold
        and (conf_eng < 0.30 or word_count_eng < 80)
    )

    if not needs_fallback:
        final_ocr_result = result_eng
        final_classification = classification_eng
        final_metadata = metadata_eng
        final_text = text_eng
    else:
        result_multi = extract_text(
            file_path, lang="eng+hin+mar+tam+tel+kan+guj+ben", return_images=True
        )
        text_multi = result_multi.get("text", "")

        classification_multi = classify(text_multi)
        metadata_multi = extract_metadata(text_multi)

        if classification_multi["confidence"] > classification_eng["confidence"]:
            final_ocr_result = result_multi
            final_classification = classification_multi
            final_metadata = metadata_multi
            final_text = text_multi
        else:
            final_ocr_result = result_eng
            final_classification = classification_eng
            final_metadata = metadata_eng
            final_text = text_eng
    final_classification, final_metadata = maybe_apply_llm_fallback(
        final_text, final_classification, final_metadata
    )
    final_ocr_text = final_ocr_result.get("text", "")
    final_ocr_confidence = final_ocr_result.get("confidence", 0.0)
    final_ocr_word_count = len(final_ocr_text.split())

    final_classification.setdefault("llm_vision_used", False)

    vision_should_run = (
        settings.LLM_VISION_ENABLED
        and final_ocr_confidence < settings.LLM_VISION_OCR_CONFIDENCE_THRESHOLD
        and final_ocr_word_count < settings.LLM_VISION_MIN_TEXT_LENGTH
    )

    if vision_should_run:
        vision_result = _run_vision_fallback(file_path, final_ocr_result, lang="eng")
        vision_text = vision_result.get("text", "")

        if vision_text:
            vision_classification = classify(vision_text)
            if vision_classification["confidence"] > final_classification["confidence"]:
                # Preserve the ORIGINAL OCR confidence - Vision improved the
                # TEXT, not OCR's own pixel-reading accuracy. Tag the source
                # so downstream consumers (UI, exports) can distinguish
                # Tesseract/EasyOCR-sourced text from Vision-sourced text.
                final_ocr_result = {
                    "text": vision_text,
                    "confidence": final_ocr_confidence,
                    "source": "vision",
                }
                final_classification = vision_classification
                final_classification["llm_vision_used"] = True
                final_metadata = extract_metadata(vision_text)

    return {
        "ocr_result": final_ocr_result,
        "classification": final_classification,
        "metadata": final_metadata,
    }