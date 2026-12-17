
// ======================================
// API CONFIGURATION
// ======================================

const API_URL = "http://127.0.0.1:8000";


// ======================================
// CUSTOMER NAVIGATION
// ======================================

function updateCustomerNavigation() {

    const token = sessionStorage.getItem("customerToken");

    const authLinks = document.getElementById("customerAuthLinks");
    const dashboardLink = document.getElementById("customerDashboardLink");
    const logoutBtn = document.getElementById("customerLogoutBtn");

    if (authLinks) {
        authLinks.style.display = token ? "none" : "flex";
    }

    if (dashboardLink) {
        dashboardLink.style.display = token ? "flex" : "none";
    }

    if (logoutBtn) {
        logoutBtn.addEventListener("click", function () {
            sessionStorage.removeItem("customerToken");
            sessionStorage.removeItem("customerInfo");
            window.location.reload();
        });
    }
}

updateCustomerNavigation();


// ======================================
// 1. TICKET SUBMISSION
// ======================================

const ticketForm = document.getElementById("ticketForm");
const messageInput = document.getElementById("message");
const resultDiv = document.getElementById("result");
const submitBtn = document.getElementById("submitBtn");

if (ticketForm) {

    ticketForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const message = messageInput.value.trim();

        if (!message) {
            resultDiv.textContent = "Please enter your complaint.";
            return;
        }

        submitBtn.disabled = true;
        submitBtn.textContent = "Submitting...";

        try {

            const token = sessionStorage.getItem("customerToken");

            const headers = {
                "Content-Type": "application/json"
            };

            if (token) {
                headers["Authorization"] = `Bearer ${token}`;
            }

            const response = await fetch(`${API_URL}/predict`, {
                method: "POST",
                headers,
                body: JSON.stringify({ message })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Ticket submission failed.");
            }

            // Show only customer-friendly confirmation
            resultDiv.textContent =
                `Your ticket has been submitted successfully!\n\n` +
                `Our support team will review your request and get back to you soon.\n\n` +
                `Ticket ID: ${data.ticket_id}\n\n` +
                `Please save your Ticket ID to track your request.`;

            messageInput.value = "";

        } catch (error) {

            resultDiv.textContent = error.message;
            console.error("Ticket error:", error);

        } finally {

            submitBtn.disabled = false;
            submitBtn.textContent = "Submit Complaint →";

        }

    });

}


// ======================================
// 2. TICKET TRACKING
// ======================================

const ticketIdInput = document.getElementById("ticketIdInput");
const trackBtn = document.getElementById("trackBtn");
const trackingResult = document.getElementById("trackingResult");

if (trackBtn) {

    trackBtn.addEventListener("click", async function () {

        const ticketId = ticketIdInput.value.trim();

        if (!ticketId) {
            trackingResult.textContent = "Please enter your Ticket ID.";
            return;
        }

        trackBtn.disabled = true;
        trackBtn.textContent = "Searching...";

        try {

            const response = await fetch(
                `${API_URL}/tickets/${encodeURIComponent(ticketId)}`
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Ticket not found.");
            }

            // Show only customer-relevant information
            trackingResult.textContent =
                `Ticket Found!\n\n` +
                `Ticket ID: ${data.ticket_id}\n` +
                `Current Status: ${data.status}`;

        } catch (error) {

            trackingResult.textContent = error.message;
            console.error("Tracking error:", error);

        } finally {

            trackBtn.disabled = false;
            trackBtn.textContent = "Track Ticket →";

        }

    });

}


// ==========================================
// 3. RESORA AI - RAG SUPPORT CHATBOT
// ==========================================

const chatMessages = document.getElementById("chatMessages");
const chatInput = document.getElementById("chatInput");
const sendChatBtn = document.getElementById("sendChatBtn");

let chatHistory = [];


// Display chat messages

function addChatMessage(message, sender) {

    if (!chatMessages) return;

    const messageDiv = document.createElement("div");

    messageDiv.className = `chat-message ${sender}-message`;

    const content = document.createElement("p");
    content.textContent = message;

    messageDiv.appendChild(content);
    chatMessages.appendChild(messageDiv);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// Send message to RAG chatbot

async function sendChatMessage() {

    const question = chatInput.value.trim();

    if (!question) {
        return;
    }

    addChatMessage(question, "user");

    chatInput.value = "";
    sendChatBtn.disabled = true;

    const previousHistory = [...chatHistory];

    chatHistory.push({
        role: "user",
        content: question
    });

    const loadingDiv = document.createElement("div");

    loadingDiv.className = "chat-message assistant-message";
    loadingDiv.textContent = "Resora AI is thinking...";

    chatMessages.appendChild(loadingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    try {

        const response = await fetch(`${API_URL}/ask`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question,
                history: previousHistory
            })

        });

        const data = await response.json();

        loadingDiv.remove();

        if (!response.ok) {
            throw new Error(
                data.detail || "Unable to contact Resora AI."
            );
        }

        const answer = data.answer || "I couldn't generate a response.";

        chatHistory.push({
            role: "assistant",
            content: answer
        });

        addChatMessage(answer, "assistant");

    } catch (error) {

        loadingDiv.remove();

        chatHistory = previousHistory;

        console.error("Chatbot error:", error);

        addChatMessage(
            "Sorry, Resora AI is temporarily unavailable. Please try again.",
            "assistant"
        );

    } finally {

        sendChatBtn.disabled = false;
        chatInput.focus();

    }

}


// Chatbot event listeners

if (sendChatBtn && chatInput && chatMessages) {

    sendChatBtn.addEventListener("click", sendChatMessage);

    chatInput.addEventListener("keydown", function (event) {

        if (event.key === "Enter" && !event.shiftKey) {

            event.preventDefault();
            sendChatMessage();

        }

    });

}
