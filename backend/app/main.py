
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="KnowBase API",
    description="AI Document Intelligence and Enterprise Knowledge Assistant",
    version="1.0.0"
)

# Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Temporary workspace data.
# Later, we will fetch this from PostgreSQL.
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


@app.get("/")
def home():
    return {
        "message": "Welcome to KnowBase API",
        "status": "running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "KnowBase"
    }


@app.get("/api/workspaces")
def get_workspaces():
    return {
        "total": len(WORKSPACES),
        "workspaces": WORKSPACES
    }


@app.get("/api/workspaces/{workspace_id}")
def get_workspace(workspace_id: int):
    for workspace in WORKSPACES:
        if workspace["id"] == workspace_id:
            return workspace

    raise HTTPException(
        status_code=404,
        detail="Workspace not found"
    )
