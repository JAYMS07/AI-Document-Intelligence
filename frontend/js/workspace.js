
const API_BASE_URL = "http://127.0.0.1:8000/api";

// ==========================================
// 1. WORKSPACE CONFIGURATION
// ==========================================

const workspaceIds = {
    "HR": 1,
    "Technical Documentation": 2,
    "Finance": 3,
    "General Company": 4
};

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

const workspaceFiles = {
    "HR": [],
    "Technical Documentation": [],
    "Finance": [],
    "General Company": []
};


// ==========================================
// 2. HTML ELEMENTS
// ==========================================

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


// ==========================================
// 3. CURRENT WORKSPACE
// ==========================================

const params = new URLSearchParams(window.location.search);
const requestedWorkspace = params.get("workspace");

let currentWorkspace = Object.prototype.hasOwnProperty.call(
    workspaceData,
    requestedWorkspace
) ? requestedWorkspace : "HR";

workspaceSelect.value = currentWorkspace;


// ==========================================
// 4. NOTIFICATION
// ==========================================

function showToast(message) {
    toast.textContent = message;
    toast.classList.add("show");

    setTimeout(() => {
        toast.classList.remove("show");
    }, 3000);
}


// ==========================================
// 5. FILE SIZE FORMAT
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
// 6. LOAD DOCUMENTS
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

        workspaceFiles[workspaceKey] = result.documents.map(doc => ({
            id: doc.id,
            name: doc.original_filename,
            size: formatFileSize(doc.file_size_bytes),
            extension: doc.file_type.replace(".", "").toUpperCase(),
            date: new Date(doc.uploaded_at).toLocaleDateString(),
            extractedCharacters: doc.extracted_characters,
            storedName: doc.stored_filename
        }));

        if (currentWorkspace === workspaceKey) {
            renderDocuments();
        }

        console.log("Documents loaded:", result.documents);

    } catch (error) {

        console.error("Document loading error:", error);

        if (currentWorkspace === workspaceKey) {
            showToast(error.message);
        }
    }
}


// ==========================================
// 7. CHANGE WORKSPACE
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

    const newURL = new URL(window.location.href);

    newURL.searchParams.set("workspace", currentWorkspace);

    window.history.replaceState({}, "", newURL);

    chatMessages.replaceChildren();

    addMessage(
        `Welcome to ${data.title}. Upload documents to prepare your knowledge base.`,
        "ai"
    );

    documentSearch.value = "";

    loadDocuments(currentWorkspace);
}

workspaceSelect.addEventListener("change", changeWorkspace);


// ==========================================
// 8. RENDER DOCUMENT LIBRARY
// ==========================================

function renderDocuments() {

    const files = workspaceFiles[currentWorkspace];

    const search = documentSearch.value.toLowerCase().trim();

    const filteredFiles = files.filter(file =>
        file.name.toLowerCase().includes(search)
    );

    documentCount.textContent = files.length;

    documentList.replaceChildren();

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

        // Delete button
        const deleteButton = document.createElement("button");

        deleteButton.type = "button";
        deleteButton.textContent = "Delete";
        deleteButton.className = "delete-document-btn";

        deleteButton.style.backgroundColor = "#dc3545";
        deleteButton.style.color = "#ffffff";
        deleteButton.style.border = "none";
        deleteButton.style.padding = "8px 14px";
        deleteButton.style.borderRadius = "6px";
        deleteButton.style.cursor = "pointer";
        deleteButton.style.marginLeft = "auto";

        deleteButton.addEventListener("click", () => {
            deleteDocument(file);
        });

        item.append(icon, details, deleteButton);

        documentList.appendChild(item);
    });
}


// ==========================================
// 9. DELETE DOCUMENT
// ==========================================

async function deleteDocument(file) {

    const confirmed = window.confirm(
        `Are you sure you want to delete "${file.name}"?\n\nThis action cannot be undone.`
    );

    if (!confirmed) {
        return;
    }

    const workspaceId = workspaceIds[currentWorkspace];

    try {

        const response = await fetch(
            `${API_BASE_URL}/workspaces/${workspaceId}/documents/${encodeURIComponent(file.id)}`,
            {
                method: "DELETE"
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Unable to delete document."
            );
        }

        showToast("Document deleted successfully!");

        await loadDocuments(currentWorkspace);

    } catch (error) {

        console.error("Document deletion error:", error);

        showToast(error.message);
    }
}


// ==========================================
// 10. UPLOAD DOCUMENTS
// ==========================================

async function uploadDocuments(selectedFiles) {

    const uploadWorkspace = currentWorkspace;

    const workspaceId = workspaceIds[uploadWorkspace];

    let successfulUploads = 0;

    documentUpload.disabled = true;

    try {

        await loadDocuments(uploadWorkspace);

        for (const file of selectedFiles) {

            const extension = file.name.split(".").pop().toLowerCase();

            if (!["pdf", "docx", "txt"].includes(extension)) {
                showToast("Unsupported file: " + file.name);
                continue;
            }

            if (file.size === 0) {
                showToast(file.name + " is empty.");
                continue;
            }

            if (file.size > 10 * 1024 * 1024) {
                showToast(file.name + " exceeds the 10 MB limit.");
                continue;
            }

            const alreadyExists = workspaceFiles[uploadWorkspace]
                .some(existing =>
                    existing.name.toLowerCase() === file.name.toLowerCase()
                );

            if (alreadyExists) {
                showToast(file.name + " is already listed.");
                continue;
            }

            const formData = new FormData();

            formData.append("file", file);

            try {

                showToast("Uploading " + file.name + "...");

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

                await loadDocuments(uploadWorkspace);

                successfulUploads++;

            } catch (error) {

                console.error("Upload error:", error);

                showToast(file.name + ": " + error.message);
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
// 11. FILE INPUT EVENT
// ==========================================

documentUpload.addEventListener("change", function () {

    const selectedFiles = Array.from(this.files);

    if (selectedFiles.length === 0) {
        return;
    }

    uploadDocuments(selectedFiles);
});


// ==========================================
// 12. DOCUMENT SEARCH
// ==========================================

documentSearch.addEventListener("input", renderDocuments);


// ==========================================
// 13. ADD CHAT MESSAGE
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

    return wrapper;
}


// ==========================================
// 14. SAFE MARKDOWN INLINE FORMATTING
// ==========================================

function appendInlineMarkdown(container, text) {

    // Supports bold, italic and inline code.
    // Uses text nodes instead of unsafe innerHTML.

    const pattern = /(\*\*.*?\*\*|__.*?__|\*[^*\n]+\*|`[^`]+`)/g;

    let lastIndex = 0;
    let match;

    while ((match = pattern.exec(text)) !== null) {

        if (match.index > lastIndex) {
            container.appendChild(
                document.createTextNode(
                    text.slice(lastIndex, match.index)
                )
            );
        }

        const token = match[0];

        if (token.startsWith("**") || token.startsWith("__")) {

            const bold = document.createElement("strong");

            bold.textContent = token.slice(2, -2);

            container.appendChild(bold);

        } else if (token.startsWith("`")) {

            const code = document.createElement("code");

            code.textContent = token.slice(1, -1);

            container.appendChild(code);

        } else {

            const italic = document.createElement("em");

            italic.textContent = token.slice(1, -1);

            container.appendChild(italic);
        }

        lastIndex = pattern.lastIndex;
    }

    if (lastIndex < text.length) {
        container.appendChild(
            document.createTextNode(text.slice(lastIndex))
        );
    }
}


// ==========================================
// 15. RENDER AI ANSWER MARKDOWN
// ==========================================

function renderMarkdown(container, markdown) {

    const lines = String(markdown || "").split("\n");

    let currentList = null;
    let currentListType = null;

    function closeList() {
        currentList = null;
        currentListType = null;
    }

    lines.forEach(rawLine => {

        const line = rawLine.trim();

        if (!line) {
            closeList();
            return;
        }

        // Headings
        const headingMatch = line.match(/^#{1,3}\s+(.+)$/);

        if (headingMatch) {

            closeList();

            const heading = document.createElement(
                line.startsWith("### ") ? "h4" :
                line.startsWith("## ") ? "h3" : "h3"
            );

            appendInlineMarkdown(heading, headingMatch[1]);

            container.appendChild(heading);

            return;
        }

        // Bullet lists
        const bulletMatch = line.match(/^[-*•]\s+(.+)$/);

        // Numbered lists
        const numberMatch = line.match(/^\d+[.)]\s+(.+)$/);

        if (bulletMatch || numberMatch) {

            const listType = bulletMatch ? "ul" : "ol";

            if (!currentList || currentListType !== listType) {

                closeList();

                currentList = document.createElement(listType);

                currentListType = listType;

                container.appendChild(currentList);
            }

            const item = document.createElement("li");

            appendInlineMarkdown(
                item,
                bulletMatch ? bulletMatch[1] : numberMatch[1]
            );

            currentList.appendChild(item);

            return;
        }

        closeList();

        const paragraph = document.createElement("p");

        appendInlineMarkdown(paragraph, line);

        container.appendChild(paragraph);
    });
}


// ==========================================
// 16. DISPLAY AI ANSWER AND SOURCES
// ==========================================

function addChatAnswer(answer, sources) {

    const wrapper = document.createElement("div");
    wrapper.className = "ai-message";

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = "✦";

    const content = document.createElement("div");
    content.className = "message-content";

    const heading = document.createElement("strong");
    heading.textContent = "KnowBase AI";

    content.appendChild(heading);

    const answerContainer = document.createElement("div");
    answerContainer.className = "ai-answer";

    renderMarkdown(answerContainer, answer);

    content.appendChild(answerContainer);

    // Group duplicate document sources
    const uniqueSources = new Map();

    sources.forEach(source => {

        const name = source.document_name || "Unknown document";

        if (!uniqueSources.has(name)) {
            uniqueSources.set(name, {
                name: name,
                chunks: new Set()
            });
        }

        if (source.chunk_index !== undefined) {
            uniqueSources.get(name).chunks.add(source.chunk_index);
        }
    });

    if (uniqueSources.size > 0) {

        const sourceHeading = document.createElement("strong");

        sourceHeading.textContent = "Sources";

        sourceHeading.style.display = "block";
        sourceHeading.style.marginTop = "12px";

        const sourceList = document.createElement("ul");
        sourceList.className = "chat-sources";

        uniqueSources.forEach(source => {

            const item = document.createElement("li");

            const chunkNumbers = Array.from(source.chunks)
                .sort((a, b) => a - b);

            item.textContent = chunkNumbers.length > 0
                ? `${source.name} (Chunks: ${chunkNumbers.join(", ")})`
                : source.name;

            sourceList.appendChild(item);
        });

        content.append(sourceHeading, sourceList);

    } else {

        const sourceNote = document.createElement("small");

        sourceNote.textContent = "No document sources were returned.";

        content.appendChild(sourceNote);
    }

    wrapper.append(avatar, content);

    chatMessages.appendChild(wrapper);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// ==========================================
// 17. SEND QUESTION TO GEMINI BACKEND
// ==========================================

async function sendChatQuestion(question) {

    const workspaceId = workspaceIds[currentWorkspace];

    if (!workspaceId) {
        showToast("Invalid workspace selected.");
        return;
    }

    const submitButton = chatForm.querySelector(
        'button[type="submit"]'
    );

    if (submitButton) {
        submitButton.disabled = true;
    }

    chatInput.disabled = true;

    const loadingMessage = addMessage(
        "Searching your workspace documents...",
        "ai"
    );

    try {

        const response = await fetch(
            `${API_BASE_URL}/workspaces/${workspaceId}/chat`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    question: question,
                    top_k: 3
                })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Unable to get an answer."
            );
        }

        loadingMessage.remove();

        addChatAnswer(
            result.answer,
            result.sources || []
        );

    } catch (error) {

        console.error("Chat request error:", error);

        loadingMessage.remove();

        addMessage(
            "Sorry, I couldn't process your question. " + error.message,
            "ai"
        );

    } finally {

        chatInput.disabled = false;

        if (submitButton) {
            submitButton.disabled = false;
        }

        chatInput.focus();
    }
}


// ==========================================
// 18. CHAT FORM SUBMISSION
// ==========================================

chatForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const question = chatInput.value.trim();

    if (!question) {
        return;
    }

    addMessage(question, "user");

    chatInput.value = "";

    await sendChatQuestion(question);
});


// ==========================================
// 19. SUGGESTED QUESTIONS
// ==========================================

document.querySelectorAll(".suggestion").forEach(button => {

    button.addEventListener("click", () => {

        chatInput.value = button.textContent;

        chatInput.focus();
    });
});


// ==========================================
// 20. INITIAL PAGE SETUP
// ==========================================

changeWorkspace();
