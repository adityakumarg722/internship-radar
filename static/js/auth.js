
const csrfMeta = document.querySelector(
    'meta[name="csrf-token"]'
);

const csrfToken = csrfMeta ? csrfMeta.content : "";

const messageElement = document.getElementById("message");


function showMessage(message) {
    if (messageElement) {
        messageElement.textContent = message;
    }
}


async function sendRequest(url, data) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRF-Token": csrfToken
        },
        body: JSON.stringify(data)
    });

    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.detail || "Something went wrong.");
    }

    return result;
}


// Registration
const registerForm = document.getElementById("registerForm");

if (registerForm) {
    registerForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const data = {
            full_name: document.getElementById("full_name").value,
            email: document.getElementById("email").value,
            password: document.getElementById("password").value,
            degree: document.getElementById("degree").value,
            graduation_year: Number(
                document.getElementById("graduation_year").value
            )
        };

        try {
            const result = await sendRequest(
                "/api/auth/register",
                data
            );

            showMessage(result.message + " Redirecting to login...");

            registerForm.reset();

            setTimeout(() => {
                window.location.href = "/login";
            }, 1200);

        } catch (error) {
            showMessage(error.message);
        }
    });
}


// Login
const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const data = {
            email: document.getElementById("email").value,
            password: document.getElementById("password").value
        };

        try {
            const result = await sendRequest(
                "/api/auth/login",
                data
            );

            showMessage(result.message + " Redirecting...");

            loginForm.reset();

            const redirectUrl =
                result.redirect_url || "/dashboard";

            setTimeout(() => {
                window.location.href = redirectUrl;
            }, 800);

        } catch (error) {
            showMessage(error.message);
        }
    });
}


// Logout
const logoutButton = document.getElementById("logoutButton");

if (logoutButton) {
    logoutButton.addEventListener("click", async () => {
        try {
            const response = await fetch("/api/auth/logout", {
                method: "POST",
                headers: {
                    "X-CSRF-Token": csrfToken
                }
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Logout failed.");
            }

            window.location.href = "/login";

        } catch (error) {
            showMessage(error.message);
        }
    });
}
