from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware

import uuid
import json
from pathlib import Path
from datetime import datetime, timezone

import fitz
from docx import Document as WordDocument


# ==========================================
# 1. FILE STORAGE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_DIR = BASE_DIR / "uploads"
TEXT_DIR = BASE_DIR / "extracted_text"
METADATA_FILE = BASE_DIR / "documents.json"

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
TEXT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="KnowBase API",
    description="AI Document Intelligence and Enterprise Knowledge Assistant",
    version="1.0.0"
)


# ==========================================
# 3. CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:5501",
        "http://127.0.0.1:5501"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# 4. WORKSPACE DATA
# ==========================================

WORKSPACES = [
    {
        "id": 1,
        "key": "HR",
        "name": "HR Workspace",
        "category": "Human Resources",
        "description": "Employee policies, recruitment documents, leave policies, and HR guidelines.",
        "icon": "♙",
        "icon_class": "hr-icon"
    },
    {
        "id": 2,
        "key": "Technical Documentation",
        "name": "Technical Documentation",
        "category": "Engineering",
        "description": "Technical manuals, API documentation, architecture, and development guides.",
        "icon": "⌘",
        "icon_class": "tech-icon"
    },
    {
        "id": 3,
        "key": "Finance",
        "name": "Finance Workspace",
        "category": "Finance",
        "description": "Financial reports, budgets, invoices, and company expense documents.",
        "icon": "₹",
        "icon_class": "finance-icon"
    },
    {
        "id": 4,
        "key": "General Company",
        "name": "General Company",
        "category": "All Departments",
        "description": "Company announcements, general guidelines, reports, and shared organizational knowledge.",
        "icon": "▤",
        "icon_class": "general-icon"
    }
]


# ==========================================
# 5. DOCUMENT METADATA STORAGE
# ==========================================

def load_document_metadata():
    if not METADATA_FILE.exists():
        return {}

    try:
        with METADATA_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)

    except json.JSONDecodeError as error:
        raise HTTPException(
            status_code=500,
            detail="Document metadata file is corrupted."
        ) from error

    except OSError as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to read document metadata."
        ) from error


def save_document_metadata(metadata):
    try:
        with METADATA_FILE.open("w", encoding="utf-8") as file:
            json.dump(metadata, file, indent=4)

    except OSError as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to save document metadata."
        ) from error


# ==========================================
# 6. DOCUMENT TEXT EXTRACTION
# ==========================================

def extract_pdf_text(file_path):
    text = []

    with fitz.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            page_text = page.get_text()
            text.append(f"\n--- Page {page_number} ---\n{page_text}")

    return "\n".join(text)


def extract_docx_text(file_path):
    document = WordDocument(file_path)
    content = []

    # Extract paragraphs
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            content.append(paragraph.text)

    # Extract tables
    for table in document.tables:
        for row in table.rows:
            content.append(" | ".join(cell.text for cell in row.cells))

    return "\n".join(content)


def extract_txt_text(file_path):
    return file_path.read_text(
        encoding="utf-8-sig",
        errors="replace"
    )


# ==========================================
# 7. ROOT API
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to KnowBase API",
        "status": "Running",
        "version": "1.0.0"
    }


# ==========================================
# 8. HEALTH CHECK API
# ==========================================

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "KnowBase API"
    }


# ==========================================
# 9. GET ALL WORKSPACES
# ==========================================

@app.get("/api/workspaces")
def get_workspaces():
    return {
        "total": len(WORKSPACES),
        "workspaces": WORKSPACES
    }


# ==========================================
# 10. GET SINGLE WORKSPACE
# ==========================================

@app.get("/api/workspaces/{workspace_id}")
def get_workspace(workspace_id: int):
    workspace = next(
        (w for w in WORKSPACES if w["id"] == workspace_id),
        None
    )

    if workspace is None:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found"
        )

    return workspace


# ==========================================
# 11. GET WORKSPACE DOCUMENTS
# ==========================================

@app.get("/api/workspaces/{workspace_id}/documents")
def get_workspace_documents(workspace_id: int):
    workspace = next(
        (w for w in WORKSPACES if w["id"] == workspace_id),
        None
    )

    if workspace is None:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found"
        )

    metadata = load_document_metadata()
    documents = metadata.get(str(workspace_id), [])

    return {
        "workspace": workspace["name"],
        "total": len(documents),
        "documents": documents
    }


# ==========================================
# 12. UPLOAD DOCUMENT API
# ==========================================

@app.post("/api/workspaces/{workspace_id}/documents/upload")
def upload_document(
    workspace_id: int,
    file: UploadFile = File(...)
):
    # Validate workspace
    workspace = next(
        (w for w in WORKSPACES if w["id"] == workspace_id),
        None
    )

    if workspace is None:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found"
        )

    # Validate filename
    original_name = Path(file.filename or "").name

    if not original_name:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    # Validate extension
    extension = Path(original_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are supported."
        )

    # Read file with size limit
    file_content = file.file.read(MAX_FILE_SIZE + 1)

    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Maximum file size is 10 MB."
        )

    # Create workspace upload directory
    workspace_dir = UPLOAD_DIR / str(workspace_id)
    workspace_dir.mkdir(parents=True, exist_ok=True)

    # Generate unique document ID and stored filename
    document_id = uuid.uuid4().hex
    stored_name = f"{document_id}{extension}"
    file_path = workspace_dir / stored_name

    # Save original uploaded file
    try:
        file_path.write_bytes(file_content)
    except OSError as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to save uploaded document."
        ) from error

    # Prepare extracted-text file location
    workspace_text_dir = TEXT_DIR / str(workspace_id)
    workspace_text_dir.mkdir(parents=True, exist_ok=True)

    text_filename = f"{document_id}.txt"
    text_path = workspace_text_dir / text_filename

    # Extract document text and save it
    try:
        if extension == ".pdf":
            extracted_text = extract_pdf_text(file_path)
        elif extension == ".docx":
            extracted_text = extract_docx_text(file_path)
        else:
            extracted_text = extract_txt_text(file_path)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail=(
                    "No readable text found in the document. "
                    "Scanned PDFs may require OCR."
                )
            )

        text_path.write_text(extracted_text, encoding="utf-8")

    except HTTPException:
        file_path.unlink(missing_ok=True)
        text_path.unlink(missing_ok=True)
        raise

    except Exception as error:
        file_path.unlink(missing_ok=True)
        text_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=422,
            detail=f"Unable to extract or save document text: {error}"
        ) from error

    # Create document metadata
    document_info = {
        "id": document_id,
        "original_filename": original_name,
        "stored_filename": stored_name,
        "text_filename": text_filename,
        "file_type": extension,
        "file_size_bytes": len(file_content),
        "extracted_characters": len(extracted_text),
        "uploaded_at": datetime.now(timezone.utc).isoformat()
    }

    # Save metadata
    try:
        metadata = load_document_metadata()

        workspace_documents = metadata.get(
            str(workspace_id),
            []
        )

        workspace_documents.append(document_info)
        metadata[str(workspace_id)] = workspace_documents

        save_document_metadata(metadata)

    except Exception:
        file_path.unlink(missing_ok=True)
        text_path.unlink(missing_ok=True)
        raise

    # Return successful response
    return {
        "message": "Document uploaded and processed successfully.",
        "workspace": workspace["name"],
        "document": document_info
    }
