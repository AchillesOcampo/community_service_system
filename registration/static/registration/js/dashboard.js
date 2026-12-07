let allRegistrations = [];

const searchInput = document.getElementById("request-search");
const serviceFilter = document.getElementById("service-filter");
const tableBody = document.getElementById("request-table-body");
const loadingMessage = document.getElementById("request-loading");
const errorMessage = document.getElementById("request-error");
const resultCount = document.getElementById("request-count");


async function loadRegistrations() {
    loadingMessage.textContent = "Loading requests...";
    errorMessage.textContent = "";
    errorMessage.classList.add("d-none");

    try {
        const response = await fetch("/api/registrations/");

        if (!response.ok) {
            if (response.status === 401) {
                throw new Error("Authentication required. Please log in.");
            }

            throw new Error(`Unable to load requests (HTTP ${response.status}).`);
        }

        const data = await response.json();

        if (!Array.isArray(data.registrations)) {
            throw new Error("The server returned an invalid request list.");
        }

        allRegistrations = data.registrations;
        renderRegistrations();
        loadingMessage.textContent = "";
    } catch (error) {
        loadingMessage.textContent = "";
        errorMessage.textContent = error.message;
        errorMessage.classList.remove("d-none");
        console.error("Request loading error:", error);
    }
}


function appendCell(row, value) {
    const cell = document.createElement("td");
    cell.textContent = value ?? "";
    row.appendChild(cell);
}


function appendActionLinks(row, registration) {
    const cell = document.createElement("td");
    cell.className = "text-end text-nowrap";

    const reviewLink = document.createElement("a");
    reviewLink.className = "btn btn-primary btn-sm rounded-pill px-3";
    reviewLink.href = `/registration/requests/${registration.id}/review/`;
    const icon = document.createElement("i");
    icon.className = "bi bi-clipboard-check me-1";
    reviewLink.append(icon, document.createTextNode("Review"));

    cell.appendChild(reviewLink);
    row.appendChild(cell);
}


function appendStatusBadge(row, status) {
    const cell = document.createElement("td");
    const badge = document.createElement("span");
    const statusClasses = {
        Pending: "badge-soft-warning",
        Accepted: "badge-soft-success",
        Denied: "badge-soft-danger"
    };

    badge.className =
        `badge rounded-pill ${statusClasses[status] || "badge-soft-primary"}`;
    badge.textContent = status ?? "";
    cell.appendChild(badge);
    row.appendChild(cell);
}


function renderRegistrations() {
    const searchTerm = searchInput.value.trim().toLowerCase();
    const selectedService = serviceFilter.value;
    const pendingRegistrations = allRegistrations.filter(
        registration => registration.status === "Pending"
    );

    const filteredRegistrations = pendingRegistrations.filter(registration => {
        const name = (registration.student_name || "").toLowerCase();
        const section = (registration.year_and_section || "").toLowerCase();
        const matchesSearch =
            name.includes(searchTerm) || section.includes(searchTerm);
        const matchesService =
            selectedService === "" ||
            String(registration["service__id"]) === selectedService;

        return matchesSearch && matchesService;
    });

    tableBody.replaceChildren();

    if (filteredRegistrations.length === 0) {
        const row = document.createElement("tr");
        const cell = document.createElement("td");
        cell.colSpan = 6;
        cell.className = "text-muted";
        cell.textContent = "No pending requests match the current filters.";
        row.appendChild(cell);
        tableBody.appendChild(row);
    } else {
        filteredRegistrations.forEach(registration => {
            const row = document.createElement("tr");
            appendCell(row, registration.student_name);
            appendCell(row, registration.year_and_section);
            appendCell(row, registration.email);
            appendCell(row, registration["service__title"]);
            appendStatusBadge(row, registration.status);
            appendActionLinks(row, registration);
            tableBody.appendChild(row);
        });
    }

    resultCount.textContent =
        `Showing ${filteredRegistrations.length} of ${pendingRegistrations.length} pending requests`;
}


searchInput.addEventListener("input", renderRegistrations);
serviceFilter.addEventListener("change", renderRegistrations);

loadRegistrations();
