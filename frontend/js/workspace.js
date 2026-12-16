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

const chatHistoryList = document.getElementById("chatHistoryList");
const newChatButton = document.getElementById("newChatButton");
const conversationCount = document.getElementById("conversationCount");

let currentConversationId = null;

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

    currentConversationId = null;

    chatMessages.replaceChildren();

    addMessage(
        `Welcome to ${data.title}. Upload documents to prepare your knowledge base.`,
        "ai"
    );

    documentSearch.value = "";

    loadDocuments(currentWorkspace);
    loadChatHistory();
    loadDatasets(currentWorkspace);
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
                line.startsWith("### ") ? "h4" : "h3"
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

    (sources || []).forEach(source => {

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
// 17. SEND QUESTION TO BACKEND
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
                    top_k: 3,
                    conversation_id: currentConversationId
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

        currentConversationId =
            result.conversation_id || currentConversationId;

        addChatAnswer(
            result.answer,
            result.sources || []
        );

        await loadChatHistory();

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
// 20. LOAD CHAT HISTORY
// ==========================================

async function loadChatHistory() {

    if (!chatHistoryList) {
        return;
    }

    const workspaceId = workspaceIds[currentWorkspace];

    try {

        const response = await fetch(
            `${API_BASE_URL}/workspaces/${workspaceId}/conversations`
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Unable to load chat history."
            );
        }

        chatHistoryList.replaceChildren();

        const conversations = result.conversations || [];

        if (conversationCount) {
            conversationCount.textContent = conversations.length;
        }

        if (conversations.length === 0) {

            const empty = document.createElement("p");
            empty.textContent = "No previous conversations";

            chatHistoryList.appendChild(empty);

            return;
        }

        conversations.forEach(conversation => {

            const item = document.createElement("div");
            item.className = "history-item";

            const openButton = document.createElement("button");
            openButton.type = "button";
            openButton.textContent = conversation.title;
            openButton.className = "history-open-btn";

            openButton.addEventListener("click", () => {
                openConversation(conversation.id);
            });

            const renameButton = document.createElement("button");
            renameButton.type = "button";
            renameButton.textContent = "Rename";

            renameButton.addEventListener("click", () => {
                renameChat(conversation);
            });

            const deleteButton = document.createElement("button");
            deleteButton.type = "button";
            deleteButton.textContent = "Delete";

            deleteButton.addEventListener("click", () => {
                deleteChat(conversation.id);
            });

            item.append(openButton, renameButton, deleteButton);

            chatHistoryList.appendChild(item);
        });

    } catch (error) {

        console.error("Chat history error:", error);

        showToast(error.message);
    }
}


// ==========================================
// 21. OPEN PREVIOUS CONVERSATION
// ==========================================

async function openConversation(conversationId) {

    const workspaceId = workspaceIds[currentWorkspace];

    try {

        const response = await fetch(
            `${API_BASE_URL}/workspaces/${workspaceId}/conversations/${conversationId}`
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Unable to open conversation."
            );
        }

        if (!result.conversation) {
            throw new Error("Conversation data was not returned.");
        }

        currentConversationId = conversationId;

        chatMessages.replaceChildren();

        const messages = result.conversation.messages || [];

        if (messages.length === 0) {

            addMessage(
                "This conversation is empty. Ask a question to begin.",
                "ai"
            );

        }

        messages.forEach(message => {

            if (message.role === "user") {

                addMessage(message.content, "user");

            } else if (
                message.role === "assistant" ||
                message.role === "ai"
            ) {

                addChatAnswer(
                    message.content,
                    message.sources || []
                );

            }

        });

        showToast("Conversation opened successfully.");

    } catch (error) {

        console.error("Open conversation error:", error);

        showToast(error.message);
    }
}


// ==========================================
// 22. CREATE NEW CHAT
// ==========================================

function startNewChat() {

    currentConversationId = null;

    chatMessages.replaceChildren();

    addMessage(
        `Welcome to ${currentWorkspace}. Ask a question about your workspace documents.`,
        "ai"
    );

    chatInput.value = "";

    chatInput.focus();

    showToast("New chat started.");
}

if (newChatButton) {
    newChatButton.addEventListener("click", startNewChat);
}


// ==========================================
// 23. RENAME CHAT
// ==========================================

async function renameChat(conversation) {

    const newTitle = window.prompt(
        "Enter a new conversation title:",
        conversation.title
    );

    if (newTitle === null) {
        return;
    }

    if (!newTitle.trim()) {

        showToast("Title cannot be empty.");

        return;
    }

    const workspaceId = workspaceIds[currentWorkspace];

    try {

        const response = await fetch(
            `${API_BASE_URL}/workspaces/${workspaceId}/conversations/${conversation.id}`,
            {
                method: "PATCH",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    title: newTitle.trim()
                })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Unable to rename conversation."
            );
        }

        await loadChatHistory();

        showToast("Conversation renamed successfully.");

    } catch (error) {

        console.error("Rename conversation error:", error);

        showToast(error.message);
    }
}


// ==========================================
// 24. DELETE CHAT
// ==========================================

async function deleteChat(conversationId) {

    const confirmed = window.confirm(
        "Are you sure you want to delete this conversation?"
    );

    if (!confirmed) {
        return;
    }

    const workspaceId = workspaceIds[currentWorkspace];

    try {

        const response = await fetch(
            `${API_BASE_URL}/workspaces/${workspaceId}/conversations/${conversationId}`,
            {
                method: "DELETE"
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Unable to delete conversation."
            );
        }

        if (currentConversationId === conversationId) {
            startNewChat();
        }

        await loadChatHistory();

        showToast("Conversation deleted successfully.");

    } catch (error) {

        console.error("Delete conversation error:", error);

        showToast(error.message);
    }
}


// ==========================================
// 25. INITIAL PAGE SETUP
// ==========================================


// ==========================================
// 26. DATASET INTELLIGENCE
// ==========================================

const datasetUpload = document.getElementById("datasetUpload");
const datasetUploadStatus = document.getElementById("datasetUploadStatus");
const datasetSelect = document.getElementById("datasetSelect");
const datasetSheetSelect = document.getElementById("datasetSheetSelect");
const deleteDatasetButton = document.getElementById("deleteDatasetButton");
const datasetInfo = document.getElementById("datasetInfo");
const datasetQuestionForm = document.getElementById("datasetQuestionForm");
const datasetQuestionInput = document.getElementById("datasetQuestionInput");
const datasetAskButton = document.getElementById("datasetAskButton");
const datasetAnswer = document.getElementById("datasetAnswer");

let currentDatasets = [];
let selectedDataset = null;


// ==========================================
// 27. DATASET NOTIFICATION
// ==========================================

function showDatasetStatus(message, isError = false) {
    if (!datasetUploadStatus) return;

    datasetUploadStatus.textContent = message;
    datasetUploadStatus.style.color = isError ? "#dc3545" : "#198754";
}


// ==========================================
// 28. LOAD DATASETS
// ==========================================

async function loadDatasets(workspaceKey = currentWorkspace) {

    const workspaceId = workspaceIds[workspaceKey];

    if (!workspaceId || !datasetSelect) return;

    try {
        const response = await fetch(
            `${API_BASE_URL}/workspaces/${workspaceId}/datasets`
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Unable to load datasets.");
        }

        if (currentWorkspace !== workspaceKey) return;

        currentDatasets = result.datasets || [];

        datasetSelect.replaceChildren();

        const defaultOption = document.createElement("option");
        defaultOption.value = "";
        defaultOption.textContent = "Select a dataset";
        datasetSelect.appendChild(defaultOption);

        currentDatasets.forEach(dataset => {
            const option = document.createElement("option");
            option.value = dataset.id;
            option.textContent = dataset.original_filename;
            datasetSelect.appendChild(option);
        });

        selectedDataset = null;

        datasetSheetSelect.replaceChildren();
        datasetSheetSelect.disabled = true;

        deleteDatasetButton.disabled = true;
        datasetAskButton.disabled = true;
        datasetQuestionInput.disabled = true;

        datasetInfo.replaceChildren();
        datasetAnswer.replaceChildren();

        if (currentDatasets.length === 0) {

            showDatasetStatus("No datasets uploaded in this workspace.");

            const message = document.createElement("p");
            message.textContent = "Upload a CSV or Excel file to get started.";
            datasetInfo.appendChild(message);

        } else {
            showDatasetStatus(
                `${currentDatasets.length} dataset(s) available.`
            );
        }

    } catch (error) {
        console.error("Dataset loading error:", error);
        showDatasetStatus(error.message, true);
    }
}


// ==========================================
// 29. DATASET SELECTION
// ==========================================

async function selectDataset(datasetId) {

    const workspaceId = workspaceIds[currentWorkspace];

    if (!datasetId) {

        selectedDataset = null;

        datasetSheetSelect.replaceChildren();
        datasetSheetSelect.disabled = true;

        deleteDatasetButton.disabled = true;
        datasetAskButton.disabled = true;
        datasetQuestionInput.disabled = true;

        datasetInfo.replaceChildren();
        datasetAnswer.replaceChildren();

        return;
    }

    // Disable controls while dataset details load.
    datasetAskButton.disabled = true;
    datasetQuestionInput.disabled = true;
    deleteDatasetButton.disabled = true;

    try {

        const response = await fetch(
            `${API_BASE_URL}/workspaces/${workspaceId}/datasets/${encodeURIComponent(datasetId)}`
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Unable to load dataset details.");
        }

        selectedDataset = result.dataset;

        datasetSheetSelect.replaceChildren();

        selectedDataset.sheets.forEach(sheet => {

            const option = document.createElement("option");
            option.value = sheet.sheet_name;
            option.textContent = sheet.sheet_name;

            datasetSheetSelect.appendChild(option);
        });

        datasetSheetSelect.disabled = false;

        deleteDatasetButton.disabled = false;

        // IMPORTANT: Enable Analyze after dataset selection.
        datasetAskButton.disabled = false;
        datasetQuestionInput.disabled = false;

        renderDatasetInfo();

        datasetAnswer.replaceChildren();

        showDatasetStatus("Dataset selected successfully.");

    } catch (error) {

        selectedDataset = null;

        console.error("Dataset selection error:", error);

        showDatasetStatus(error.message, true);

        datasetAskButton.disabled = true;
        datasetQuestionInput.disabled = true;
        deleteDatasetButton.disabled = true;
    }
}

if (datasetSelect) {
    datasetSelect.addEventListener("change", function () {
        selectDataset(this.value);
    });
}


// ==========================================
// 30. DISPLAY DATASET INFORMATION
// ==========================================

function renderDatasetInfo() {

    if (!selectedDataset) return;

    const sheetName = datasetSheetSelect.value;

    const sheet = selectedDataset.sheets.find(
        item => item.sheet_name === sheetName
    );

    if (!sheet) return;

    datasetInfo.replaceChildren();

    const heading = document.createElement("h3");
    heading.textContent = selectedDataset.original_filename;

    const summary = document.createElement("p");

    summary.textContent =
        `${sheet.total_rows} rows · ${sheet.total_columns} columns · ${selectedDataset.file_type.toUpperCase()}`;

    const columnHeading = document.createElement("h4");
    columnHeading.textContent = "Columns";

    const columnList = document.createElement("ul");

    sheet.columns.forEach(column => {

        const item = document.createElement("li");

        item.textContent =
            `${column.name} (${column.data_type}) · ${column.missing_values} missing`;

        columnList.appendChild(item);
    });

    const previewHeading = document.createElement("h4");
    previewHeading.textContent = "Data Preview (First 5 Rows)";

    const preview = document.createElement("pre");

    preview.textContent = JSON.stringify(
        sheet.preview,
        null,
        2
    );

    datasetInfo.append(
        heading,
        summary,
        columnHeading,
        columnList,
        previewHeading,
        preview
    );
}

if (datasetSheetSelect) {
    datasetSheetSelect.addEventListener("change", function () {

        renderDatasetInfo();

        datasetAnswer.replaceChildren();
    });
}


// ==========================================
// 31. UPLOAD DATASET
// ==========================================

async function uploadDataset(file) {

    if (!file) return;

    const workspaceId = workspaceIds[currentWorkspace];

    const extension = file.name.split(".").pop().toLowerCase();

    if (!["csv", "xlsx"].includes(extension)) {
        showDatasetStatus("Only CSV and XLSX files are supported.", true);
        return;
    }

    if (file.size === 0 || file.size > 10 * 1024 * 1024) {
        showDatasetStatus(
            "File must be non-empty and no larger than 10 MB.",
            true
        );
        return;
    }

    datasetUpload.disabled = true;

    try {

        showDatasetStatus("Uploading and processing dataset...");

        const formData = new FormData();
        formData.append("file", file);

        const response = await fetch(
            `${API_BASE_URL}/workspaces/${workspaceId}/datasets/upload`,
            {
                method: "POST",
                body: formData
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Dataset upload failed.");
        }

        await loadDatasets(currentWorkspace);

        datasetSelect.value = result.dataset.id;

        await selectDataset(result.dataset.id);

        showDatasetStatus("Dataset uploaded successfully!");

        showToast("Dataset uploaded successfully!");

    } catch (error) {

        console.error("Dataset upload error:", error);
        showDatasetStatus(error.message, true);

    } finally {

        datasetUpload.disabled = false;
        datasetUpload.value = "";
    }
}

if (datasetUpload) {
    datasetUpload.addEventListener("change", function () {

        const file = this.files[0];

        if (file) {
            uploadDataset(file);
        }
    });
}


// ==========================================
// 32. DELETE DATASET
// ==========================================

if (deleteDatasetButton) {

    deleteDatasetButton.addEventListener("click", async function () {

        if (!selectedDataset) return;

        const confirmed = window.confirm(
            `Delete "${selectedDataset.original_filename}"?\n\nThis action cannot be undone.`
        );

        if (!confirmed) return;

        const workspaceId = workspaceIds[currentWorkspace];
        const datasetId = selectedDataset.id;

        deleteDatasetButton.disabled = true;
        datasetAskButton.disabled = true;

        try {

            const response = await fetch(
                `${API_BASE_URL}/workspaces/${workspaceId}/datasets/${encodeURIComponent(datasetId)}`,
                {
                    method: "DELETE"
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Dataset deletion failed.");
            }

            await loadDatasets(currentWorkspace);

            showToast("Dataset deleted successfully!");
            showDatasetStatus("Dataset deleted successfully.");

        } catch (error) {

            console.error("Dataset deletion error:", error);

            showDatasetStatus(error.message, true);

            deleteDatasetButton.disabled = false;
            datasetAskButton.disabled = false;
        }
    });
}



 // ==========================================
 // 33. ASK DATASET QUESTION
 // ==========================================

let datasetConversationId = null;

if (datasetQuestionForm) {

    datasetQuestionForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const question = datasetQuestionInput.value.trim();

        if (!question) {
            showDatasetStatus("Enter a question first.", true);
            return;
        }

        if (!selectedDataset) {
            showDatasetStatus("Select a dataset first.", true);
            return;
        }

        const workspaceId = workspaceIds[currentWorkspace];
        const datasetId = selectedDataset.id;

        datasetAskButton.disabled = true;
        datasetQuestionInput.disabled = true;

        datasetAnswer.replaceChildren();

        const loading = document.createElement("p");
        loading.textContent = "Analyzing your dataset...";
        datasetAnswer.appendChild(loading);

        try {

            const response = await fetch(
                `${API_BASE_URL}/workspaces/${workspaceId}/datasets/${encodeURIComponent(datasetId)}/ask`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        question: question,
                        sheet_name: datasetSheetSelect.value || null,
                        conversation_id: datasetConversationId
                    })
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Dataset analysis failed.");
            }

            // Retain conversation ID for follow-up questions.
            datasetConversationId = result.conversation_id;

            datasetAnswer.replaceChildren();

            const heading = document.createElement("h3");
            heading.textContent = "KnowBase Dataset Analysis";

            const datasetName = document.createElement("p");
            datasetName.textContent = `Dataset: ${result.dataset_name}`;

            const sheetName = document.createElement("p");
            sheetName.textContent = `Sheet: ${result.sheet_name}`;

            const answerHeading = document.createElement("h4");
            answerHeading.textContent = "AI Answer";

            const answerText = document.createElement("div");
            answerText.className = "ai-answer";

            renderMarkdown(answerText, result.answer);

            const resultHeading = document.createElement("h4");
            resultHeading.textContent = "Calculated Result";

            const calculation = document.createElement("pre");
            calculation.textContent = JSON.stringify(
                result.calculated_result,
                null,
                2
            );

            datasetAnswer.append(
                heading,
                datasetName,
                sheetName,
                answerHeading,
                answerText,
                resultHeading,
                calculation
            );

            datasetQuestionInput.value = "";

            showDatasetStatus("Analysis completed successfully.");

            // Refresh the existing shared conversation history.
            if (typeof loadChatHistory === "function") {
                await loadChatHistory();
            }

        } catch (error) {

            console.error("Dataset question error:", error);

            datasetAnswer.replaceChildren();

            const errorMessage = document.createElement("p");
            errorMessage.textContent = error.message;
            errorMessage.style.color = "#dc3545";

            datasetAnswer.appendChild(errorMessage);

        } finally {

            datasetAskButton.disabled = !selectedDataset;
            datasetQuestionInput.disabled = !selectedDataset;

            if (selectedDataset) {
                datasetQuestionInput.focus();
            }
        }
    });
}

// ==========================================
// 34. INITIAL PAGE SETUP
// ==========================================

changeWorkspace();
