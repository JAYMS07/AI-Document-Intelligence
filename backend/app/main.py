
from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware

import uuid
import json
from pathlib import Path
from datetime import datetime, timezone

import fitz
from docx import Document as WordDocument
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.routes.chat import router as chat_router

from app.routes.structured_data import router as structured_data_router
from app.routes.dataset_chat import router as dataset_chat_router

from app.routes import auth

# ==========================================
# 1. FILE STORAGE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_DIR = BASE_DIR / "uploads"
TEXT_DIR = BASE_DIR / "extracted_text"
CHUNK_DIR = BASE_DIR / "chunks"
METADATA_FILE = BASE_DIR / "documents.json"

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
TEXT_DIR.mkdir(parents=True, exist_ok=True)
CHUNK_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. DOCUMENT CHUNKING CONFIGURATION
# ==========================================

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    length_function=len,
    separators=["\n\n", "\n", " ", ""]
)


def create_document_chunks(extracted_text):
    chunks = text_splitter.split_text(extracted_text)

    return [
        {
            "chunk_index": index,
            "content": chunk
        }
        for index, chunk in enumerate(chunks)
    ]


# ==========================================
# 3. FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="KnowBase API",
    description="AI Document Intelligence and Enterprise Knowledge Assistant",
    version="1.0.0"
)

app.include_router(chat_router)
app.include_router(structured_data_router)
app.include_router(dataset_chat_router)

app.include_router(auth.router)

# ==========================================
# 4. CORS CONFIGURATION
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
# 5. WORKSPACE DATA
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
# 6. DOCUMENT METADATA STORAGE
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


def delete_document_vectors(workspace_id, document_id):
    """Remove any partially indexed vectors for a document."""
    from app.services.vector_store import vector_store

    collection = vector_store.get_or_create_collection(workspace_id)
    collection.delete(where={"document_id": document_id})


# ==========================================
# 7. DOCUMENT TEXT EXTRACTION
# ==========================================

def extract_pdf_text(file_path):

    text = []

    with fitz.open(file_path) as pdf:

        for page_number, page in enumerate(pdf, start=1):

            page_text = page.get_text()

            text.append(
                f"\n--- Page {page_number} ---\n{page_text}"
            )

    return "\n".join(text)


def extract_docx_text(file_path):

    document = WordDocument(file_path)
    content = []

    for paragraph in document.paragraphs:

        if paragraph.text.strip():
            content.append(paragraph.text)

    for table in document.tables:

        for row in table.rows:

            content.append(
                " | ".join(cell.text for cell in row.cells)
            )

    return "\n".join(content)


def extract_txt_text(file_path):

    return file_path.read_text(
        encoding="utf-8-sig",
        errors="replace"
    )


# ==========================================
# 8. ROOT API
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Welcome to KnowBase API",
        "status": "Running",
        "version": "1.0.0"
    }


# ==========================================
# 9. HEALTH CHECK API
# ==========================================

@app.get("/api/health")
def health_check():

    return {
        "status": "healthy",
        "application": "KnowBase API"
    }


# ==========================================
# 10. GET ALL WORKSPACES
# ==========================================

@app.get("/api/workspaces")
def get_workspaces():

    return {
        "total": len(WORKSPACES),
        "workspaces": WORKSPACES
    }


# ==========================================
# 11. GET SINGLE WORKSPACE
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
# 12. GET WORKSPACE DOCUMENTS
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
# 13. GET DOCUMENT CHUNKS
# ==========================================

@app.get(
    "/api/workspaces/{workspace_id}/documents/{document_id}/chunks"
)
def get_document_chunks(workspace_id: int, document_id: str):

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

    document = next(
        (d for d in documents if d["id"] == document_id),
        None
    )

    if document is None:

        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    chunk_path = (
        CHUNK_DIR
        / str(workspace_id)
        / f"{document_id}.json"
    )

    if not chunk_path.exists():

        raise HTTPException(
            status_code=404,
            detail="Chunks not found for this document."
        )

    try:

        with chunk_path.open("r", encoding="utf-8") as file:
            chunks = json.load(file)

    except (OSError, json.JSONDecodeError) as error:

        raise HTTPException(
            status_code=500,
            detail="Unable to read document chunks."
        ) from error

    return {
        "workspace": workspace["name"],
        "document_id": document_id,
        "document_name": document["original_filename"],
        "total_chunks": len(chunks),
        "chunks": chunks
    }


# ==========================================
# 14. UPLOAD DOCUMENT API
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

    # Read uploaded file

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

    # Create upload directory

    workspace_dir = UPLOAD_DIR / str(workspace_id)

    workspace_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    # Generate document ID

    document_id = uuid.uuid4().hex

    stored_name = f"{document_id}{extension}"

    file_path = workspace_dir / stored_name

    # Save original document

    try:

        file_path.write_bytes(file_content)

    except OSError as error:

        raise HTTPException(
            status_code=500,
            detail="Unable to save uploaded document."
        ) from error

    # Prepare extracted text directory

    workspace_text_dir = TEXT_DIR / str(workspace_id)

    workspace_text_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    text_filename = f"{document_id}.txt"

    text_path = workspace_text_dir / text_filename

    # Prepare chunk directory

    workspace_chunk_dir = CHUNK_DIR / str(workspace_id)

    workspace_chunk_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    chunk_filename = f"{document_id}.json"

    chunk_path = workspace_chunk_dir / chunk_filename

    # Extract text and create chunks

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

        # Save extracted text

        text_path.write_text(
            extracted_text,
            encoding="utf-8"
        )

        # Divide extracted text into chunks

        chunks = create_document_chunks(extracted_text)

        if not chunks:

            raise HTTPException(
                status_code=422,
                detail="Unable to create document chunks."
            )

        # Add document ID to each chunk

        for chunk in chunks:

            chunk["document_id"] = document_id

        # Save chunks as JSON

        with chunk_path.open("w", encoding="utf-8") as file:

            json.dump(
                chunks,
                file,
                indent=4,
                ensure_ascii=False
            )

        # Generate embeddings and automatically index chunks in ChromaDB.
        # Import here so the embedding model loads only when a document is uploaded.
        from app.services.document_indexer import document_indexer

        indexed_chunks = document_indexer.index_document(
            workspace_id=workspace_id,
            document_id=document_id,
            chunk_filename=chunk_filename
        )

        if indexed_chunks != len(chunks):
            raise RuntimeError(
                f"Expected to index {len(chunks)} chunks, "
                f"but indexed {indexed_chunks}."
            )

    except HTTPException:

        try:
            delete_document_vectors(workspace_id, document_id)
        except Exception:
            pass

        file_path.unlink(missing_ok=True)
        text_path.unlink(missing_ok=True)
        chunk_path.unlink(missing_ok=True)

        raise

    except Exception as error:

        try:
            delete_document_vectors(workspace_id, document_id)
        except Exception:
            pass

        file_path.unlink(missing_ok=True)
        text_path.unlink(missing_ok=True)
        chunk_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=422,
            detail=f"Unable to process and index document: {error}"
        ) from error

    # Create document metadata

    document_info = {
        "id": document_id,
        "original_filename": original_name,
        "stored_filename": stored_name,
        "text_filename": text_filename,
        "chunk_filename": chunk_filename,
        "file_type": extension,
        "file_size_bytes": len(file_content),
        "extracted_characters": len(extracted_text),
        "total_chunks": len(chunks),
        "indexed_chunks": indexed_chunks,
        "vector_indexed": True,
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

        try:
            delete_document_vectors(workspace_id, document_id)
        except Exception:
            pass

        file_path.unlink(missing_ok=True)
        text_path.unlink(missing_ok=True)
        chunk_path.unlink(missing_ok=True)

        raise

    # Return successful response

    return {
        "message": "Document uploaded, extracted, chunked and indexed successfully.",
        "workspace": workspace["name"],
        "document": document_info
    }


# ==========================================
# 15. DELETE DOCUMENT API
# ==========================================

@app.delete(
    "/api/workspaces/{workspace_id}/documents/{document_id}"
)
def delete_document(workspace_id: int, document_id: str):

    # Validate workspace
    workspace = next(
        (w for w in WORKSPACES if w["id"] == workspace_id),
        None
    )

    if workspace is None:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found."
        )

    # Load document metadata
    metadata = load_document_metadata()

    workspace_documents = metadata.get(str(workspace_id), [])

    # Find document
    document = next(
        (d for d in workspace_documents if d["id"] == document_id),
        None
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    # Prepare file paths safely
    stored_name = document.get("stored_filename", "")
    text_name = document.get("text_filename", "")
    chunk_name = document.get("chunk_filename", "")

    filenames = [stored_name, text_name, chunk_name]

    if any(
        not name or Path(name).name != name
        for name in filenames
    ):
        raise HTTPException(
            status_code=500,
            detail="Invalid document storage metadata."
        )

    upload_path = UPLOAD_DIR / str(workspace_id) / stored_name
    text_path = TEXT_DIR / str(workspace_id) / text_name
    chunk_path = CHUNK_DIR / str(workspace_id) / chunk_name

    try:

        # 1. Delete document vectors from ChromaDB
        delete_document_vectors(workspace_id, document_id)

        # 2. Remove document from metadata
        updated_documents = [
            item for item in workspace_documents
            if item["id"] != document_id
        ]

        metadata[str(workspace_id)] = updated_documents

        save_document_metadata(metadata)

        # 3. Delete original uploaded file
        upload_path.unlink(missing_ok=True)

        # 4. Delete extracted text
        text_path.unlink(missing_ok=True)

        # 5. Delete chunk JSON file
        chunk_path.unlink(missing_ok=True)

        return {
            "success": True,
            "message": "Document deleted successfully.",
            "workspace": workspace["name"],
            "document_id": document_id,
            "document_name": document["original_filename"]
        }

    except HTTPException:
        raise

    except Exception as error:

        print("Document deletion error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="Unable to delete document."
        )
