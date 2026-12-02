
const API_BASE_URL = "http://127.0.0.1:8000/api";

// Backend workspace IDs
const workspaceIds = {
    "HR": 1,
    "Technical Documentation": 2,
    "Finance": 3,
    "General Company": 4
};


// HTML elements
const workspaceSelect = document.getElementById("workspaceSelect");
const workspaceTitle = document.getElementById("workspaceTitle");
const workspaceDescription = document.getElementById("workspaceDescription");
const breadcrumbName = document.getElementById("breadcrumbName");
const workspaceIcon = document.getElementById("workspaceIcon");

const documentUpload = document.getElementById("documentUpload");
const documentList = document.getElementById("documentList");
const documentCount = document.getElementById("documentCount");
const documentSearch = document.getElementById("documentSearch");

const chatForm = document.getElementById("chatForm");
const chatInput = document.getElementById("chatInput");
const chatMessages = document.getElementById("chatMessages");

const toast = document.getElementById("toast");


// Workspace information
const workspaceData = {
    "HR": {
        title: "HR Workspace",
        description: "Manage HR documents and find company policies using AI.",
        icon: "♙"
    },

    "Technical Documentation": {
        title: "Technical Documentation",
        description: "Explore technical manuals, API documentation and development guides.",
        icon: "⌘"
    },

    "Finance": {
        title: "Finance Workspace",
        description: "Manage financial reports, budgets and company expenses.",
        icon: "₹"
    },

    "General Company": {
        title: "General Company",
        description: "Explore shared company documents and organizational knowledge.",
        icon: "▤"
    }
};


// Documents loaded from the backend
const workspaceFiles = {
    "HR": [],
    "Technical Documentation": [],
    "Finance": [],
    "General Company": []
};


// Current workspace from URL
const params = new URLSearchParams(window.location.search);
const requestedWorkspace = params.get("workspace");

let currentWorkspace = Object.prototype.hasOwnProperty.call(
    workspaceData,
    requestedWorkspace
) ? requestedWorkspace : "HR";

workspaceSelect.value = currentWorkspace;


// ==========================================
// 1. SHOW NOTIFICATION
// ==========================================

function showToast(message) {

    toast.textContent = message;
    toast.classList.add("show");

    setTimeout(() => {
        toast.classList.remove("show");
    }, 3000);
}


// ==========================================
// 2. FORMAT FILE SIZE
// ==========================================

function formatFileSize(bytes) {

    if (bytes < 1024) {
        return bytes + " B";
    }

    if (bytes < 1024 * 1024) {
        return (bytes / 1024).toFixed(1) + " KB";
    }

    return (bytes / (1024 * 1024)).toFixed(2) + " MB";
}


// ==========================================
// 3. LOAD DOCUMENTS FROM BACKEND
// ==========================================

async function loadDocuments(workspaceKey = currentWorkspace) {

    const workspaceId = workspaceIds[workspaceKey];

    if (!workspaceId) {
        console.error("Invalid workspace:", workspaceKey);
        return;
    }

    try {

        const response = await fetch(
            `${API_BASE_URL}/workspaces/${workspaceId}/documents`
        );

        const result = await response.json();

        if (!response.ok) {

            throw new Error(
                result.detail || "Failed to load documents."
            );
        }

        // Convert backend data into frontend format
        workspaceFiles[workspaceKey] = result.documents.map(doc => ({

            id: doc.id,

            name: doc.original_filename,

            size: formatFileSize(doc.file_size_bytes),

            extension: doc.file_type
                .replace(".", "")
                .toUpperCase(),

            date: new Date(doc.uploaded_at).toLocaleDateString(),

            extractedCharacters: doc.extracted_characters,

            storedName: doc.stored_filename

        }));

        // Render only if this workspace is currently selected
        if (currentWorkspace === workspaceKey) {
            renderDocuments();
        }

        console.log(
            `${workspaceKey} documents loaded:`,
            result.documents
        );

    } catch (error) {

        console.error("Document loading error:", error);

        if (currentWorkspace === workspaceKey) {
            showToast(error.message);
        }
    }
}


// ==========================================
// 4. CHANGE WORKSPACE
// ==========================================

function changeWorkspace() {

    currentWorkspace = workspaceSelect.value;

    const data = workspaceData[currentWorkspace];

    if (!data) {
        return;
    }

    workspaceTitle.textContent = data.title;

    workspaceDescription.textContent = data.description;

    breadcrumbName.textContent = data.title;

    workspaceIcon.textContent = data.icon;


    // Update browser URL
    const newURL = new URL(window.location.href);

    newURL.searchParams.set("workspace", currentWorkspace);

    window.history.replaceState({}, "", newURL);


    // Reset chat
    chatMessages.replaceChildren();

    addMessage(
        `Welcome to ${data.title}. Upload documents to prepare your knowledge base.`,
        "ai"
    );


    // Reset document search
    documentSearch.value = "";


    // Load workspace documents from backend
    loadDocuments(currentWorkspace);
}


workspaceSelect.addEventListener("change", changeWorkspace);


// ==========================================
// 5. RENDER DOCUMENT LIBRARY
// ==========================================

function renderDocuments() {

    const files = workspaceFiles[currentWorkspace];

    const search = documentSearch.value.toLowerCase().trim();

    const filteredFiles = files.filter(file =>
        file.name.toLowerCase().includes(search)
    );

    documentCount.textContent = files.length;

    documentList.replaceChildren();


    // Empty state
    if (filteredFiles.length === 0) {

        const emptyState = document.createElement("div");

        emptyState.className = "empty-state";


        const icon = document.createElement("div");

        icon.textContent = "▤";


        const heading = document.createElement("h3");

        heading.textContent = files.length === 0
            ? "No documents yet"
            : "No matching documents";


        const description = document.createElement("p");

        description.textContent = files.length === 0
            ? "Upload documents to start building your knowledge base."
            : "Try another document name.";


        emptyState.append(icon, heading, description);

        documentList.appendChild(emptyState);

        return;
    }


    // Display documents
    filteredFiles.forEach(file => {

        const item = document.createElement("div");

        item.className = "document-item";


        const icon = document.createElement("div");

        icon.className = "file-icon";

        icon.textContent = file.extension;


        const details = document.createElement("div");

        details.className = "file-details";


        const name = document.createElement("h4");

        name.textContent = file.name;


        const info = document.createElement("p");

        info.textContent =
            `${file.size} · ${file.date} · ${file.extractedCharacters} characters extracted`;


        details.append(name, info);

        item.append(icon, details);

        documentList.appendChild(item);

    });
}


// ==========================================
// 6. UPLOAD DOCUMENTS TO FASTAPI
// ==========================================

async function uploadDocuments(selectedFiles) {

    // Capture the workspace where upload started
    const uploadWorkspace = currentWorkspace;

    const workspaceId = workspaceIds[uploadWorkspace];

    let successfulUploads = 0;

    documentUpload.disabled = true;

    try {

        // Refresh document list before checking duplicates
        await loadDocuments(uploadWorkspace);


        for (const file of selectedFiles) {

            const extension = file.name.split(".").pop().toLowerCase();


            // Validate extension
            if (!["pdf", "docx", "txt"].includes(extension)) {

                showToast("Unsupported file: " + file.name);

                continue;
            }


            // Validate empty file
            if (file.size === 0) {

                showToast(file.name + " is empty.");

                continue;
            }


            // Validate file size
            if (file.size > 10 * 1024 * 1024) {

                showToast(file.name + " exceeds the 10 MB limit.");

                continue;
            }


            // Check duplicate filename in backend-loaded list
            const alreadyExists = workspaceFiles[uploadWorkspace]
                .some(existing =>
                    existing.name.toLowerCase() === file.name.toLowerCase()
                );

            if (alreadyExists) {

                showToast(file.name + " is already listed.");

                continue;
            }


            // Prepare multipart request
            const formData = new FormData();

            formData.append("file", file);


            try {

                showToast("Uploading " + file.name + "...");


                // Send file to FastAPI
                const response = await fetch(
                    `${API_BASE_URL}/workspaces/${workspaceId}/documents/upload`,
                    {
                        method: "POST",
                        body: formData
                    }
                );


                const result = await response.json();


                if (!response.ok) {

                    throw new Error(
                        result.detail || "Document upload failed."
                    );
                }


                console.log("Upload successful:", result);


                // Reload documents from backend
                await loadDocuments(uploadWorkspace);


                successfulUploads++;


            } catch (error) {

                console.error("Upload error:", error);

                showToast(
                    file.name + ": " + error.message
                );

            }

        }


        if (successfulUploads > 0) {

            showToast(
                successfulUploads + " document(s) uploaded successfully!"
            );

        }

    } finally {

        documentUpload.disabled = false;

        documentUpload.value = "";

    }
}


// ==========================================
// 7. FILE INPUT EVENT
// ==========================================

documentUpload.addEventListener("change", function () {

    const selectedFiles = Array.from(this.files);

    if (selectedFiles.length === 0) {
        return;
    }

    uploadDocuments(selectedFiles);

});


// ==========================================
// 8. DOCUMENT SEARCH
// ==========================================

documentSearch.addEventListener("input", renderDocuments);


// ==========================================
// 9. ADD CHAT MESSAGES
// ==========================================

function addMessage(message, type) {

    const wrapper = document.createElement("div");

    wrapper.className = type === "user"
        ? "user-message"
        : "ai-message";


    const content = document.createElement("div");

    content.className = "message-content";


    const heading = document.createElement("strong");

    heading.textContent = type === "user"
        ? "You"
        : "KnowBase AI";


    const paragraph = document.createElement("p");

    paragraph.textContent = message;


    content.append(heading, paragraph);


    if (type === "ai") {

        const avatar = document.createElement("div");

        avatar.className = "message-avatar";

        avatar.textContent = "✦";

        wrapper.appendChild(avatar);

    }


    wrapper.appendChild(content);

    chatMessages.appendChild(wrapper);

    chatMessages.scrollTop = chatMessages.scrollHeight;

}


// ==========================================
// 10. DEMO CHAT
// ==========================================

chatForm.addEventListener("submit", function (event) {

    event.preventDefault();

    const question = chatInput.value.trim();

    if (!question) {
        return;
    }


    addMessage(question, "user");


    addMessage(
        "The AI document search system is still under development. " +
        "Your documents are being uploaded and processed. " +
        "RAG integration will enable answers from the " +
        currentWorkspace + " workspace.",
        "ai"
    );


    chatInput.value = "";

});


// ==========================================
// 11. SUGGESTED QUESTIONS
// ==========================================

document.querySelectorAll(".suggestion").forEach(button => {

    button.addEventListener("click", () => {

        chatInput.value = button.textContent;

        chatInput.focus();

    });

});


// ==========================================
// 12. INITIAL PAGE SETUP
// ==========================================

changeWorkspace();
