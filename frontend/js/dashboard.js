
const API_URL = "http://127.0.0.1:8000/api/workspaces";

const searchInput = document.getElementById("workspaceSearch");
const workspaceGrid = document.getElementById("workspaceGrid");
const emptyMessage = document.getElementById("emptyMessage");
const workspaceCount = document.getElementById("workspaceCount");

let workspaces = [];

// Fetch workspaces from FastAPI
async function loadWorkspaces() {
    try {
        const response = await fetch(API_URL);

        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }

        const data = await response.json();

        workspaces = data.workspaces;

        renderWorkspaces(workspaces);

        workspaceCount.textContent =
            `${data.total} WORKSPACES`;

    } catch (error) {
        console.error("Failed to load workspaces:", error);

        workspaceGrid.textContent =
            "Unable to load workspaces. Please check whether the backend is running.";

        workspaceCount.textContent = "API ERROR";
    }
}

// Create workspace cards dynamically
function renderWorkspaces(workspaceList) {
    workspaceGrid.replaceChildren();

    emptyMessage.hidden = workspaceList.length !== 0;

    workspaceList.forEach((workspace) => {

        const card = document.createElement("article");
        card.className = "workspace-card";
        card.dataset.name = workspace.key.toLowerCase();

        const cardTop = document.createElement("div");
        cardTop.className = "card-top";

        const icon = document.createElement("div");
        icon.className = `workspace-icon ${workspace.icon_class}`;
        icon.textContent = workspace.icon;

        const menu = document.createElement("span");
        menu.className = "card-menu";
        menu.textContent = "•••";

        cardTop.append(icon, menu);

        const title = document.createElement("h3");
        title.textContent = workspace.name;

        const description = document.createElement("p");
        description.textContent = workspace.description;

        const footer = document.createElement("div");
        footer.className = "card-footer";

        const category = document.createElement("span");
        category.textContent = workspace.category;

        const button = document.createElement("button");
        button.className = "open-workspace";
        button.textContent = "Open →";

        button.dataset.workspace = workspace.key;

        button.addEventListener("click", () => {
            window.location.href =
                "workspace.html?workspace=" +
                encodeURIComponent(workspace.key);
        });

        footer.append(category, button);

        card.append(cardTop, title, description, footer);

        workspaceGrid.appendChild(card);
    });
}

// Search workspaces
searchInput.addEventListener("input", function () {

    const searchValue = this.value.toLowerCase().trim();

    const filteredWorkspaces = workspaces.filter((workspace) => {

        return (
            workspace.name.toLowerCase().includes(searchValue) ||
            workspace.category.toLowerCase().includes(searchValue) ||
            workspace.description.toLowerCase().includes(searchValue)
        );
    });

    renderWorkspaces(filteredWorkspaces);

    workspaceCount.textContent =
        `${filteredWorkspaces.length} OF ${workspaces.length} WORKSPACES`;
});

// Load data when dashboard opens
loadWorkspaces();
