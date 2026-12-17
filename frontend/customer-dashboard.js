
const API_URL = "http://127.0.0.1:8000";

const token = sessionStorage.getItem("customerToken");

const customerInfo = JSON.parse(
    sessionStorage.getItem("customerInfo") || "null"
);

const ticketsContainer = document.getElementById("ticketsContainer");

// Protect dashboard
if (!token) {
    window.location.replace("customer-login.html");
}

// Display customer details
if (customerInfo) {
    document.getElementById("customerName").textContent =
        customerInfo.name || "Customer";

    document.getElementById("customerEmail").textContent =
        customerInfo.email || "";
}

// Logout
document.getElementById("logoutBtn").addEventListener("click", function() {
    sessionStorage.removeItem("customerToken");
    sessionStorage.removeItem("customerInfo");

    window.location.replace("customer-login.html");
});

// Escape HTML
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

// Load customer tickets
async function loadMyTickets() {
    if (!token) return;

    try {
        const response = await fetch(`${API_URL}/customer/my-tickets`, {
            method: "GET",
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        const data = await response.json();

        if (response.status === 401 || response.status === 403) {
            sessionStorage.removeItem("customerToken");
            sessionStorage.removeItem("customerInfo");

            window.location.replace("customer-login.html");
            return;
        }

        if (!response.ok) {
            throw new Error(data.detail || "Unable to load tickets.");
        }

        displayTickets(data);

    } catch (error) {
        ticketsContainer.textContent = error.message;
        console.error(error);
    }
}

// Display customer tickets
function displayTickets(tickets) {
    document.getElementById("totalTickets").textContent =
        tickets.length;

    document.getElementById("openTickets").textContent =
        tickets.filter(t => t.status === "Open").length;

    document.getElementById("resolvedTickets").textContent =
        tickets.filter(t => t.status === "Resolved").length;

    // Empty state
    if (tickets.length === 0) {
        ticketsContainer.innerHTML = `
            <div class="empty-state">
                <h3>No tickets yet</h3>
                <p>You haven't submitted any support tickets.</p>
                <a href="index.html">Submit your first ticket</a>
            </div>
        `;
        return;
    }

    // Customer ticket table
    ticketsContainer.innerHTML = `
        <div class="table-wrapper">
            <table class="tickets-table">
                <thead>
                    <tr>
                        <th>Ticket ID</th>
                        <th>Message</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    ${tickets.map(ticket => `
                        <tr>
                            <td>
                                <span class="ticket-id">
                                    ${escapeHTML(ticket.ticket_id)}
                                </span>
                            </td>
                            <td class="message-cell">
                                ${escapeHTML(ticket.message)}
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
                        </tr>
                    `).join("")}
                </tbody>
            </table>
        </div>
    `;
}

// Initial load
if (token) {
    loadMyTickets();
}
