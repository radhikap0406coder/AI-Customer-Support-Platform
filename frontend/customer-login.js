
const API_URL = "http://127.0.0.1:8000";

const loginForm = document.getElementById("customerLoginForm");
const loginMessage = document.getElementById("loginMessage");
const loginBtn = document.getElementById("customerLoginBtn");

loginForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    loginMessage.textContent = "";
    loginBtn.disabled = true;
    loginBtn.textContent = "Logging in...";

    try {
        const response = await fetch(`${API_URL}/customer/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Login failed.");
        }

        sessionStorage.setItem("customerToken", data.access_token);
        sessionStorage.setItem("customerInfo", JSON.stringify(data.customer));

        loginMessage.textContent = "Login successful!";

        setTimeout(() => {
            window.location.href = "customer-dashboard.html";
        }, 800);

    } catch (error) {
        loginMessage.textContent = error.message;
    } finally {
        loginBtn.disabled = false;
        loginBtn.textContent = "Login";
    }
});
