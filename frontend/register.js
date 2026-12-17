
const API_URL = "http://127.0.0.1:8000";

const registerForm = document.getElementById("registerForm");
const registerMessage = document.getElementById("registerMessage");
const registerBtn = document.getElementById("registerBtn");

registerForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    registerMessage.textContent = "";
    registerBtn.disabled = true;
    registerBtn.textContent = "Creating account...";

    try {
        const response = await fetch(`${API_URL}/customer/register`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ name, email, password })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Registration failed.");
        }

        registerMessage.textContent = "Account created successfully! Redirecting to login...";

        setTimeout(() => {
            window.location.href = "customer-login.html";
        }, 1500);

    } catch (error) {
        registerMessage.textContent = error.message;
    } finally {
        registerBtn.disabled = false;
        registerBtn.textContent = "Create Account";
    }
});
