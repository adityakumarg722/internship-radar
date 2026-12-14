
"use strict";

// --------------------------------------------------
// CSRF TOKEN
// --------------------------------------------------

function getAdminCsrfToken() {
    const csrfMeta = document.querySelector(
        'meta[name="csrf-token"]'
    );

    return csrfMeta
        ? csrfMeta.getAttribute("content")
        : "";
}

// --------------------------------------------------
// ADMIN LOGOUT
// --------------------------------------------------

const adminLogoutButton = document.getElementById(
    "adminLogoutButton"
);

if (adminLogoutButton) {
    adminLogoutButton.addEventListener("click", async () => {
        const csrfToken = getAdminCsrfToken();

        if (!csrfToken) {
            alert("Security token missing. Please refresh the page.");
            return;
        }

        adminLogoutButton.disabled = true;
        adminLogoutButton.textContent = "Logging out...";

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
            alert(error.message);

            adminLogoutButton.disabled = false;
            adminLogoutButton.textContent = "Logout";
        }
    });
}

// --------------------------------------------------
// ADMIN LISTING MODERATION
// --------------------------------------------------

const moderationForms = document.querySelectorAll(
    ".admin-moderation-form"
);

const moderationMessage = document.getElementById(
    "adminModerationMessage"
);

function showModerationMessage(message, success) {
    if (!moderationMessage) {
        return;
    }

    moderationMessage.textContent = message;

    moderationMessage.className = success
        ? "admin-feedback success"
        : "admin-feedback error";
}

moderationForms.forEach((form) => {
    form.addEventListener("submit", async (event) => {
        event.preventDefault();

        const csrfToken = getAdminCsrfToken();

        if (!csrfToken) {
            showModerationMessage(
                "Security token missing. Please refresh the page.",
                false
            );
            return;
        }

        const internshipId = form.dataset.internshipId;
        const status = form.elements.status.value;
        const sourceType = form.elements.source_type.value.trim();
        const sourceUrl = form.elements.source_url.value.trim();
        const expiryDate = form.elements.expires_at.value;

        const vacancyConfirmed =
            form.elements.vacancy_confirmed.checked;

        const formMessage = form.querySelector(
            ".admin-form-message"
        );

        if (status === "Verified" && !vacancyConfirmed) {
            formMessage.textContent =
                "Confirm that you checked the specific vacancy before verification.";

            formMessage.className = "admin-form-message error";
            return;
        }

        const payload = {
            status: status,
            source_type: sourceType || null,
            source_url: sourceUrl || null,
            expires_at: expiryDate || null,
            vacancy_confirmed: vacancyConfirmed
        };

        const submitButton = form.querySelector(
            'button[type="submit"]'
        );

        submitButton.disabled = true;
        submitButton.textContent = "Saving...";
        formMessage.textContent = "";

        try {
            const response = await fetch(
                `/api/admin/internships/${internshipId}/verification`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRF-Token": csrfToken
                    },
                    body: JSON.stringify(payload)
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.detail || "Unable to update listing."
                );
            }

            formMessage.textContent = result.message;
            formMessage.className = "admin-form-message success";

            showModerationMessage(
                `Internship #${internshipId} updated successfully. Refreshing dashboard...`,
                true
            );

            window.setTimeout(() => {
                window.location.reload();
            }, 900);

        } catch (error) {
            formMessage.textContent = error.message;
            formMessage.className = "admin-form-message error";

            showModerationMessage(error.message, false);

            submitButton.disabled = false;
            submitButton.textContent = "Save Changes";
        }
    });
});

// --------------------------------------------------
// MODERATION AUDIT HISTORY
// --------------------------------------------------

const historyTableBody = document.getElementById(
    "adminHistoryTableBody"
);

const historyCount = document.getElementById(
    "adminHistoryCount"
);

const historyMessage = document.getElementById(
    "adminHistoryMessage"
);

const historyFilterForm = document.getElementById(
    "adminHistoryFilterForm"
);

const historyInternshipId = document.getElementById(
    "historyInternshipId"
);

const clearHistoryFilterButton = document.getElementById(
    "clearHistoryFilter"
);

function createHistoryCell(value) {
    const cell = document.createElement("td");

    cell.textContent =
        value === null || value === undefined || value === ""
            ? "—"
            : String(value);

    return cell;
}

function createStatusBadge(status) {
    const badge = document.createElement("span");

    badge.className =
        `admin-status status-${String(status).toLowerCase()}`;

    badge.textContent = status;

    return badge;
}

function createStatusChangeCell(previousStatus, newStatus) {
    const cell = document.createElement("td");

    const previousBadge = createStatusBadge(previousStatus);
    const arrow = document.createElement("span");
    const newBadge = createStatusBadge(newStatus);

    arrow.className = "admin-history-arrow";
    arrow.textContent = "→";

    cell.append(
        previousBadge,
        arrow,
        newBadge
    );

    return cell;
}

function createSourceChangeCell(previousSource, newSource) {
    const cell = document.createElement("td");

    const oldValue = document.createElement("div");
    oldValue.className = "admin-history-old-value";
    oldValue.textContent = previousSource || "No source";

    const newValue = document.createElement("div");
    newValue.className = "admin-history-new-value";
    newValue.textContent = newSource || "No source";

    cell.append(oldValue, newValue);

    return cell;
}

function displayHistory(records) {
    historyTableBody.replaceChildren();

    if (!records.length) {
        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 7;
        cell.textContent = "No moderation history found.";

        row.appendChild(cell);
        historyTableBody.appendChild(row);

        return;
    }

    records.forEach((record) => {
        const row = document.createElement("tr");

        const dateValue = record.changed_at
            ? new Date(record.changed_at).toLocaleString()
            : "Not available";

        row.appendChild(createHistoryCell(dateValue));

        row.appendChild(
            createHistoryCell(
                `#${record.internship_id} — ${record.internship_role}`
            )
        );

        row.appendChild(
            createHistoryCell(record.company_name)
        );

        row.appendChild(
            createHistoryCell(
                `${record.admin_name} (#${record.admin_user_id})`
            )
        );

        row.appendChild(
            createStatusChangeCell(
                record.previous_status,
                record.new_status
            )
        );

        row.appendChild(
            createSourceChangeCell(
                record.previous_source_type,
                record.new_source_type
            )
        );

        row.appendChild(
            createSourceChangeCell(
                record.previous_expires_at,
                record.new_expires_at
            )
        );

        historyTableBody.appendChild(row);
    });
}

async function loadModerationHistory(internshipId = "") {
    historyMessage.textContent = "Loading moderation history...";
    historyMessage.className = "admin-history-message";

    historyTableBody.replaceChildren();

    const params = new URLSearchParams();

    params.set("limit", "100");

    if (internshipId) {
        params.set("internship_id", internshipId);
    }

    try {
        const response = await fetch(
            `/api/admin/moderation-history?${params.toString()}`
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Unable to load moderation history."
            );
        }

        displayHistory(result.history);

        historyCount.textContent =
            `${result.count} records`;

        historyMessage.textContent = result.count
            ? "Moderation history loaded successfully."
            : "No moderation actions have been recorded yet.";

        historyMessage.className =
            "admin-history-message success";

    } catch (error) {
        historyCount.textContent = "Unavailable";

        historyMessage.textContent = error.message;
        historyMessage.className =
            "admin-history-message error";

        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 7;
        cell.textContent = "Unable to retrieve history.";

        row.appendChild(cell);
        historyTableBody.appendChild(row);
    }
}

if (historyFilterForm) {
    historyFilterForm.addEventListener("submit", (event) => {
        event.preventDefault();

        const internshipId = historyInternshipId.value.trim();

        if (
            internshipId &&
            (!/^\d+$/.test(internshipId) || Number(internshipId) <= 0)
        ) {
            historyMessage.textContent =
                "Enter a valid positive internship ID.";

            historyMessage.className =
                "admin-history-message error";

            return;
        }

        loadModerationHistory(internshipId);
    });
}

if (clearHistoryFilterButton) {
    clearHistoryFilterButton.addEventListener("click", () => {
        historyInternshipId.value = "";
        loadModerationHistory();
    });
}

// Load the latest moderation history when the dashboard opens.
if (historyTableBody) {
    loadModerationHistory();
}