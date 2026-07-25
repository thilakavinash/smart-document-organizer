import re
from app.ai_engine.ocr.ocr_service import extract_with_fallback

files = {
    "JioCinema": r"processed_documents\Aadhaar\Aadhaar_PlatformServicesJioCinema.pdf",
    "OTTDiscovery": r"processed_documents\Aadhaar\Aadhaar_OTTDiscovery_Jan116.pdf",
    "DrivingLicense_JioFiber": r"processed_documents\Driving_License\Driving_License_JioFiber.png",
}

for label, path in files.items():
    print(f"--- {label} ---")
    try:
        result = extract_with_fallback(path)
        text = result["ocr_result"]["text"]
        print("CLASSIFIED:", result["classification"])
        print("TEXT SAMPLE:", text[:300])
    except Exception as e:
        print("ERROR:", e)
    print()
