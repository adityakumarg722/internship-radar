const applicationCsrfToken = document.querySelector(
    'meta[name="csrf-token"]'
)?.content;


// Save an internship from the internship details page.
const saveApplicationButton = document.getElementById(
    "save-application-button"
);

if (saveApplicationButton) {
    saveApplicationButton.addEventListener("click", async () => {
        const internshipId = saveApplicationButton.dataset.internshipId;
        const messageElement = document.getElementById(
            "application-message"
        );

        if (!applicationCsrfToken) {
            messageElement.textContent =
                "Security token missing. Refresh the page.";
            return;
        }

        saveApplicationButton.disabled = true;

        try {
            const response = await fetch(
                `/api/applications/${internshipId}/save`,
                {
                    method: "POST",
                    headers: {
                        "X-CSRF-Token": applicationCsrfToken
                    }
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.detail || "Unable to save application."
                );
            }

            messageElement.textContent = result.message;
            saveApplicationButton.textContent = "Saved to Applications";

        } catch (error) {
            messageElement.textContent = error.message;
            saveApplicationButton.disabled = false;
        }
    });
}


// Update an application's status.
document.querySelectorAll(".update-status-button").forEach((button) => {
    button.addEventListener("click", async () => {
        const internshipId = button.dataset.internshipId;

        const statusSelect = document.getElementById(
            `status-${internshipId}`
        );

        const messageElement = document.getElementById(
            `application-message-${internshipId}`
        );

        if (!applicationCsrfToken) {
            messageElement.textContent =
                "Security token missing. Refresh the page.";
            return;
        }

        button.disabled = true;

        try {
            const response = await fetch(
                `/api/applications/${internshipId}/status`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRF-Token": applicationCsrfToken
                    },
                    body: JSON.stringify({
                        status: statusSelect.value
                    })
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.detail || "Unable to update status."
                );
            }

            messageElement.textContent = result.message;

        } catch (error) {
            messageElement.textContent = error.message;

        } finally {
            button.disabled = false;
        }
    });
});


// Save or update an application's notes.
document.querySelectorAll(".save-notes-button").forEach((button) => {
    button.addEventListener("click", async () => {
        const internshipId = button.dataset.internshipId;

        const notesField = document.getElementById(
            `notes-${internshipId}`
        );

        const messageElement = document.getElementById(
            `application-message-${internshipId}`
        );

        if (!applicationCsrfToken) {
            messageElement.textContent =
                "Security token missing. Refresh the page.";
            return;
        }

        button.disabled = true;

        try {
            const response = await fetch(
                `/api/applications/${internshipId}/notes`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRF-Token": applicationCsrfToken
                    },
                    body: JSON.stringify({
                        notes: notesField.value
                    })
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.detail || "Unable to save notes."
                );
            }

            messageElement.textContent = result.message;

        } catch (error) {
            messageElement.textContent = error.message;

        } finally {
            button.disabled = false;
        }
    });
});