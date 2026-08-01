# 📄 DOCUMENTIQ – AI-Powered Smart Document Organizer

DOCUMENTIQ is an AI-powered document management platform that automatically extracts, classifies, organizes, and searches documents using OCR and machine learning.

The application supports bulk document uploads and intelligently organizes them into categorized folders while providing searchable metadata through a modern web interface.

---

## ✨ Features

- 📂 Bulk ZIP document upload
- 📄 Supports PDF and image documents
- 🔍 OCR using PaddleOCR with optional Tesseract fallback
- 🤖 AI-powered document classification
- 📝 Automatic metadata extraction
- 📁 Smart folder organization
- 📊 Dashboard with document statistics
- 🔎 Search and filter documents
- 📤 Export organized documents
- 🔄 Document reprocessing (Rescan)
- 🌐 REST API built with FastAPI
- 💻 Modern React frontend

---

# 🏗️ Architecture

```
Frontend (React + Vite)
            │
            ▼
      FastAPI Backend
            │
            ▼
Document Processing Pipeline

Upload
   │
   ▼
Image Enhancement
   │
   ▼
OCR (PaddleOCR)
   │
   ▼
Metadata Extraction
   │
   ▼
Document Classification
   │
   ▼
Folder Organization
   │
   ▼
Database Storage
```

---

# 🛠 Tech Stack

## Backend

- FastAPI
- SQLAlchemy
- SQLite
- PaddleOCR
- PaddlePaddle
- OpenCV
- Tesseract OCR
- PyMuPDF
- PDFPlumber
- NumPy
- Scikit-Learn
- Google Gemini (LLM Fallback)

## Frontend

- React
- Vite
- TypeScript
- TanStack Router
- React Query
- Tailwind CSS
- Radix UI

---

# 📁 Project Structure

```
smart-document-organizer/

├── backend/
│   ├── app/
│   ├── uploads/
│   ├── processed_documents/
│   ├── storage/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
│
├── docs/
├── tests/
└── README.md
```

---

# ⚙️ Installation

## Clone Repository

```bash
git clone https://github.com/thilakavinash/smart-document-organizer.git
cd smart-document-organizer
```

---

## Backend Setup

Create a virtual environment

```bash
python -m venv venv
```

Activate

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run backend

```bash
uvicorn app.main:app --reload
```

Backend runs on

```
http://localhost:8000
```

API Documentation

```
http://localhost:8000/docs
```

---

## Frontend Setup

```bash
cd frontend

npm install

npm run dev
```

Frontend runs on

```
http://localhost:5173
```

---

# 📄 Supported Documents

- Aadhaar Card
- PAN Card
- Passport
- Driving License
- Voter ID
- Bank Statements
- Salary Slips
- Electricity Bills
- Water Bills
- Gas Bills
- Telecom Bills
- Insurance Documents
- Tax Documents
- Medical Reports
- Receipts
- Invoices
- Rental Agreements
- Quotations
- Reports

---

# ⚡ OCR Pipeline

```
Input Document

↓

Image Enhancement

↓

PaddleOCR

↓

OCR Confidence Evaluation

↓

Tesseract Fallback (Optional)

↓

Metadata Extraction

↓

Document Classification

↓

Folder Organization

↓

Database Storage
```

---

# 🔍 Search Features

- Search by filename
- Search by document type
- Search by extracted text
- Search by person name
- Search by document number

---

# 📊 Dashboard

The dashboard provides:

- Total Documents
- Document Categories
- Processing Status
- Recently Uploaded Documents
- Processing Statistics

---

# 🚀 Future Improvements

- PostgreSQL Support
- Docker Deployment
- User Authentication
- Cloud Storage Integration
- Multi-language OCR
- AI-based Document Summarization
- Duplicate Document Detection
- Batch Processing Queue

---

# 📜 License

This project is intended for educational and research purposes.

---

# 👨‍💻 Author

**Thilak Avinash**

GitHub:
https://github.com/thilakavinash

---

## ⭐ If you like this project

Give it a ⭐ on GitHub.
