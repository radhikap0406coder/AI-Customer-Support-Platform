
// ===== AUTHENTICATION =====

const API_URL = "http://127.0.0.1:8000";
const adminToken = sessionStorage.getItem("adminToken");

if (!adminToken) {
    window.location.replace("login.html");
}

function logout() {
    sessionStorage.removeItem("adminToken");
    window.location.replace("login.html");
}

// Add logout button
const logoutBtn = document.createElement("button");
logoutBtn.textContent = "Logout";
logoutBtn.className = "logout-btn";

Object.assign(logoutBtn.style, {
    padding: "10px 18px",
    border: "none",
    borderRadius: "8px",
    background: "#fee2e2",
    color: "#dc2626",
    cursor: "pointer",
    fontWeight: "600"
});

logoutBtn.addEventListener("click", logout);

const refreshBtn = document.getElementById("refreshBtn");

if (refreshBtn && refreshBtn.parentElement) {
    refreshBtn.parentElement.appendChild(logoutBtn);
}


// ===== AUTHORIZED API REQUEST =====

async function authorizedFetch(url, options = {}) {

    const token = sessionStorage.getItem("adminToken");

    if (!token) {
        logout();
        throw new Error("UNAUTHORIZED");
    }

    const headers = {
        ...options.headers,
        Authorization: `Bearer ${token}`
    };

    const response = await fetch(url, {
        ...options,
        headers
    });

    if (response.status === 401) {
        logout();
        throw new Error("UNAUTHORIZED");
    }

    return response;
}


// ===== DASHBOARD ELEMENTS =====

const ticketsContainer = document.getElementById("ticketsContainer");

const searchInput = document.getElementById("searchInput");
const departmentFilter = document.getElementById("departmentFilter");
const priorityFilter = document.getElementById("priorityFilter");
const statusFilter = document.getElementById("statusFilter");

let allTickets = [];
let sentimentChart = null;


// ===== FETCH TICKETS =====

async function loadTickets() {

    refreshBtn.disabled = true;
    refreshBtn.textContent = "Loading...";

    ticketsContainer.textContent = "Fetching tickets...";

    try {

        const response = await authorizedFetch(`${API_URL}/tickets`);

        if (!response.ok) {
            throw new Error("Unable to fetch tickets.");
        }

        allTickets = await response.json();

        updateStats();
        populateDepartments();
        filterTickets();

    } catch (error) {

        if (error.message === "UNAUTHORIZED") return;

        ticketsContainer.textContent =
            "Unable to load tickets. Please check whether the backend is running.";

        console.error("Dashboard error:", error);

    } finally {

        refreshBtn.disabled = false;
        refreshBtn.textContent = "↻ Refresh Tickets";

    }
}


// ===== UPDATE DASHBOARD STATISTICS =====

function updateStats() {

    document.getElementById("totalTickets").textContent =
        allTickets.length;

    document.getElementById("openTickets").textContent =
        allTickets.filter(t => t.status === "Open").length;

    document.getElementById("progressTickets").textContent =
        allTickets.filter(t => t.status === "In Progress").length;

    document.getElementById("resolvedTickets").textContent =
        allTickets.filter(t => t.status === "Resolved").length;

    const positive = allTickets.filter(
        t => t.sentiment === "Positive"
    ).length;

    const neutral = allTickets.filter(
        t => t.sentiment === "Neutral"
    ).length;

    const negative = allTickets.filter(
        t => t.sentiment === "Negative"
    ).length;

    document.getElementById("positiveTickets").textContent = positive;
    document.getElementById("neutralTickets").textContent = neutral;
    document.getElementById("negativeTickets").textContent = negative;

    updateSentimentChart(positive, neutral, negative);
}


// ===== POPULATE DEPARTMENTS =====

function populateDepartments() {

    const selectedDepartment = departmentFilter.value;

    const departments = [
        ...new Set(
            allTickets
                .map(t => t.department)
                .filter(Boolean)
        )
    ];

    departmentFilter.innerHTML =
        '<option value="">All Departments</option>';

    departments.forEach(department => {

        const option = document.createElement("option");

        option.value = department;
        option.textContent = department;

        departmentFilter.appendChild(option);

    });

    if (departments.includes(selectedDepartment)) {
        departmentFilter.value = selectedDepartment;
    }
}


// ===== DISPLAY TICKETS =====

function displayTickets(tickets) {

    if (tickets.length === 0) {

        ticketsContainer.innerHTML = `
            <div class="empty-state">
                <div>▤</div>
                <h3>No tickets found</h3>
                <p>Try changing your search or filter options.</p>
            </div>
        `;

        return;
    }

    ticketsContainer.innerHTML = `
        <div class="table-wrapper">

            <table class="tickets-table">

                <thead>
                    <tr>
                        <th>Ticket ID</th>
                        <th>Customer Message</th>
                        <th>Department</th>
                        <th>Priority</th>
                        <th>Sentiment</th>
                        <th>Status</th>
                        <th>Update Status</th>
                    </tr>
                </thead>

                <tbody>

                    ${tickets.map(ticket => {

                        const ticketId = escapeHTML(ticket.ticket_id);

                        const sentiment = ticket.sentiment || "Unknown";
                        const sentimentClass = sentiment.toLowerCase();

                        return `
                            <tr>

                                <td>
                                    <span class="ticket-id">
                                        ${ticketId.slice(0, 8)}...
                                    </span>
                                </td>

                                <td class="message-cell">
                                    ${escapeHTML(ticket.message)}
                                </td>

                                <td>
                                    ${escapeHTML(ticket.department)}
                                </td>

                                <td>
                                    <span class="priority-badge priority-${escapeHTML(
                                        String(ticket.priority || "unknown").toLowerCase()
                                    )}">
                                        ${escapeHTML(ticket.priority || "Unknown")}
                                    </span>
                                </td>

                                <td>
                                    <span class="sentiment-badge sentiment-${escapeHTML(sentimentClass)}">
                                        ${escapeHTML(sentiment)}
                                    </span>
                                </td>

                                <td>
                                    <span class="status-badge status-${escapeHTML(
                                        String(ticket.status || "unknown")
                                            .toLowerCase()
                                            .replace(/\s+/g, "-")
                                    )}">
                                        ${escapeHTML(ticket.status || "Unknown")}
                                    </span>
                                </td>

                                <td>
                                    <select
                                        class="status-select"
                                        data-ticket-id="${ticketId}"
                                        aria-label="Update ticket status"
                                    >
                                        <option value="Open" ${ticket.status === "Open" ? "selected" : ""}>Open</option>

                                        <option value="In Progress" ${ticket.status === "In Progress" ? "selected" : ""}>In Progress</option>

                                        <option value="Resolved" ${ticket.status === "Resolved" ? "selected" : ""}>Resolved</option>

                                        <option value="Closed" ${ticket.status === "Closed" ? "selected" : ""}>Closed</option>
                                    </select>
                                </td>

                            </tr>
                        `;

                    }).join("")}

                </tbody>

            </table>

        </div>
    `;
}


// ===== ESCAPE CUSTOMER TEXT =====

function escapeHTML(value) {

    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);

}


// ===== SEARCH AND FILTER =====

function filterTickets() {

    const search = searchInput.value.toLowerCase().trim();
    const department = departmentFilter.value;
    const priority = priorityFilter.value;
    const status = statusFilter.value;

    const filtered = allTickets.filter(ticket => {

        const ticketId = String(ticket.ticket_id || "").toLowerCase();
        const message = String(ticket.message || "").toLowerCase();

        return (

            (ticketId.includes(search) || message.includes(search)) &&

            (!department || ticket.department === department) &&

            (!priority ||
                String(ticket.priority || "").toLowerCase() === priority) &&

            (!status || ticket.status === status)

        );

    });

    displayTickets(filtered);
}


// ===== UPDATE TICKET STATUS =====

async function updateTicketStatus(ticketId, newStatus, selectElement) {

    selectElement.disabled = true;

    try {

        const response = await authorizedFetch(
            `${API_URL}/tickets/${encodeURIComponent(ticketId)}/status`,
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    status: newStatus
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Status update failed.");
        }

        const ticket = allTickets.find(
            t => t.ticket_id === ticketId
        );

        if (ticket) {
            ticket.status = newStatus;
        }

        updateStats();
        filterTickets();

    } catch (error) {

        if (error.message === "UNAUTHORIZED") return;

        alert(error.message);
        loadTickets();

    }

}


// ===== STATUS SELECT EVENT =====

ticketsContainer.addEventListener("change", function(event) {

    if (event.target.classList.contains("status-select")) {

        const ticketId = event.target.dataset.ticketId;
        const newStatus = event.target.value;

        updateTicketStatus(
            ticketId,
            newStatus,
            event.target
        );

    }

});


// ===== SENTIMENT CHART =====

function updateSentimentChart(positive, neutral, negative) {

    const canvas = document.getElementById("sentimentChart");

    if (!canvas) return;

    if (sentimentChart) {
        sentimentChart.destroy();
    }

    sentimentChart = new Chart(canvas, {

        type: "doughnut",

        data: {

            labels: [
                "Positive",
                "Neutral",
                "Negative"
            ],

            datasets: [{

                data: [
                    positive,
                    neutral,
                    negative
                ],

                backgroundColor: [
                    "#22c55e",
                    "#f59e0b",
                    "#ef4444"
                ],

                borderWidth: 0,
                hoverOffset: 7

            }]

        },

        options: {

            responsive: true,
            maintainAspectRatio: false,
            cutout: "68%",

            plugins: {

                legend: {
                    position: "bottom",

                    labels: {
                        padding: 22,
                        usePointStyle: true
                    }
                }

            }

        }

    });

}


// ===== EVENT LISTENERS =====

refreshBtn.addEventListener("click", loadTickets);

searchInput.addEventListener("input", filterTickets);

departmentFilter.addEventListener("change", filterTickets);

priorityFilter.addEventListener("change", filterTickets);

statusFilter.addEventListener("change", filterTickets);


// ===== INITIAL LOAD =====

if (adminToken) {
    loadTickets();
}
