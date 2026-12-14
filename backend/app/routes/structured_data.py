
import uuid
import json
import shutil

from pathlib import Path
from datetime import datetime, timezone

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.structured_data import process_structured_file


router = APIRouter()

BASE_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIR = BASE_DIR / "structured_uploads"
DATA_DIR = BASE_DIR / "structured_data"
METADATA_FILE = BASE_DIR / "structured_documents.json"

MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {".csv", ".xlsx"}
VALID_WORKSPACES = [1, 2, 3, 4]

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# METADATA FUNCTIONS
# ==========================================

def load_metadata():
    if not METADATA_FILE.exists():
        return {}

    with METADATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_metadata(metadata):
    temporary_file = METADATA_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4, ensure_ascii=False)

    temporary_file.replace(METADATA_FILE)


# ==========================================
# 1. UPLOAD DATASET
# ==========================================

@router.post("/api/workspaces/{workspace_id}/datasets/upload")
def upload_dataset(
    workspace_id: int,
    file: UploadFile = File(...)
):
    if workspace_id not in VALID_WORKSPACES:
        raise HTTPException(404, "Workspace not found.")

    original_name = Path(file.filename or "").name

    if not original_name:
        raise HTTPException(400, "Invalid filename.")

    extension = Path(original_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            400,
            "Only CSV and XLSX files are supported."
        )

    content = file.file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(400, "Uploaded file is empty.")

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(413, "Maximum file size is 10 MB.")

    dataset_id = uuid.uuid4().hex

    workspace_upload_dir = UPLOAD_DIR / str(workspace_id)
    workspace_data_dir = DATA_DIR / str(workspace_id) / dataset_id

    workspace_upload_dir.mkdir(parents=True, exist_ok=True)
    workspace_data_dir.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{dataset_id}{extension}"
    file_path = workspace_upload_dir / stored_filename

    try:
        file_path.write_bytes(content)

        processing_result = process_structured_file(
            file_path=file_path,
            extension=extension,
            output_dir=workspace_data_dir
        )

        dataset_info = {
            "id": dataset_id,
            "original_filename": original_name,
            "stored_filename": stored_filename,
            "file_type": extension,
            "file_size_bytes": len(content),
            "total_sheets": processing_result["total_sheets"],
            "sheets": processing_result["sheets"],
            "uploaded_at": datetime.now(timezone.utc).isoformat()
        }

        metadata = load_metadata()
        documents = metadata.get(str(workspace_id), [])
        documents.append(dataset_info)
        metadata[str(workspace_id)] = documents

        save_metadata(metadata)

        return {
            "success": True,
            "message": "Dataset uploaded and processed successfully.",
            "workspace_id": workspace_id,
            "dataset": dataset_info
        }

    except Exception as error:
        file_path.unlink(missing_ok=True)
        shutil.rmtree(workspace_data_dir, ignore_errors=True)

        print("Dataset upload error:", str(error))

        raise HTTPException(
            422,
            "Unable to process the uploaded dataset."
        ) from error


# ==========================================
# 2. LIST WORKSPACE DATASETS
# ==========================================

@router.get("/api/workspaces/{workspace_id}/datasets")
def list_datasets(workspace_id: int):

    if workspace_id not in VALID_WORKSPACES:
        raise HTTPException(404, "Workspace not found.")

    metadata = load_metadata()
    datasets = metadata.get(str(workspace_id), [])

    return {
        "success": True,
        "workspace_id": workspace_id,
        "total_datasets": len(datasets),
        "datasets": datasets
    }


# ==========================================
# 3. GET DATASET DETAILS
# ==========================================

@router.get("/api/workspaces/{workspace_id}/datasets/{dataset_id}")
def get_dataset(workspace_id: int, dataset_id: str):

    if workspace_id not in VALID_WORKSPACES:
        raise HTTPException(404, "Workspace not found.")

    metadata = load_metadata()
    datasets = metadata.get(str(workspace_id), [])

    dataset = next(
        (item for item in datasets if item["id"] == dataset_id),
        None
    )

    if dataset is None:
        raise HTTPException(404, "Dataset not found.")

    return {
        "success": True,
        "dataset": dataset
    }


# ==========================================
# 4. DELETE DATASET
# ==========================================

@router.delete("/api/workspaces/{workspace_id}/datasets/{dataset_id}")
def delete_dataset(workspace_id: int, dataset_id: str):

    if workspace_id not in VALID_WORKSPACES:
        raise HTTPException(404, "Workspace not found.")

    metadata = load_metadata()
    datasets = metadata.get(str(workspace_id), [])

    dataset = next(
        (item for item in datasets if item["id"] == dataset_id),
        None
    )

    if dataset is None:
        raise HTTPException(404, "Dataset not found.")

    updated_datasets = [
        item for item in datasets
        if item["id"] != dataset_id
    ]

    metadata[str(workspace_id)] = updated_datasets

    save_metadata(metadata)

    file_path = (
        UPLOAD_DIR
        / str(workspace_id)
        / dataset["stored_filename"]
    )

    data_path = (
        DATA_DIR
        / str(workspace_id)
        / dataset_id
    )

    file_path.unlink(missing_ok=True)
    shutil.rmtree(data_path, ignore_errors=True)

    return {
        "success": True,
        "message": "Dataset deleted successfully.",
        "dataset_id": dataset_id
    }
